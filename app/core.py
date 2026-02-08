import json
import os
import time
import re
from docx import Document
from llama_cpp import Llama
from config import LOG_FILE, APP_DIR

# Debug log file for LLM responses
DEBUG_LOG_FILE = APP_DIR / "llm_debug.log"

def clean_json_control_chars(text: str) -> str:
    """
    Clean invalid control characters and invalid byte sequences from JSON string.
    JSON standard only allows \n (0x0A), \r (0x0D), \t (0x09).
    Other control characters (0x00-0x1F) must be removed.
    Also handles invalid UTF-8 byte sequences.
    
    Args:
        text: Text to clean
        
    Returns:
        Cleaned text
    """
    # First ensure text is valid UTF-8
    try:
        # If text contains invalid bytes, try to fix
        if isinstance(text, bytes):
            text = text.decode('utf-8', errors='replace')
        else:
            # Ensure string is valid UTF-8
            text.encode('utf-8').decode('utf-8')
    except (UnicodeDecodeError, UnicodeEncodeError):
        # If encoding fails, use error handling strategy
        try:
            text = text.encode('utf-8', errors='replace').decode('utf-8', errors='replace')
        except Exception:
            pass
    
    # Keep allowed control characters: \n, \r, \t
    # Remove other invisible control characters
    result = []
    for char in text:
        code = ord(char)
        if code == 9 or code == 10 or code == 13:
            result.append(char)
        elif code < 32:
            continue
        elif 0xD800 <= code <= 0xDFFF:
            continue
        else:
            result.append(char)
    return ''.join(result)

class AnonymizerEngine:
    def __init__(self, model_path):
        if not os.path.exists(model_path):
            raise FileNotFoundError(f"Model not found at: {model_path}")

        # Detect model type from filename for appropriate chat_format
        model_name_lower = os.path.basename(model_path).lower()
        if "qwen" in model_name_lower:
            chat_format = "qwen"
        elif "llama" in model_name_lower:
            chat_format = "llama-2"
        else:
            chat_format = "chatml"  # default

        try:
            # Try GPU first (Metal on Mac)
            self.llm = Llama(
                model_path=model_path,
                n_ctx=2048,
                n_gpu_layers=-1,
                verbose=False,
                chat_format=chat_format
            )
        except Exception as e:
            # Detect architecture issues or file corruption
            print(f"[WARN] GPU load failed: {e}, trying CPU fallback...")
            try:
                # Fallback to CPU
                self.llm = Llama(
                    model_path=model_path,
                    n_ctx=2048,
                    n_gpu_layers=0,
                    verbose=False,
                    chat_format=chat_format
                )
            except Exception as e2:
                # Fail Fast: Provide as much detail as possible for the crash
                error_msg = f"Failed to load model from file: {model_path}. \nError: {e2}"
                if "key not found" in str(e2).lower():
                    error_msg += "\n(Note: This might be due to incorrect GGUF metadata/architecture in the model file.)"
                raise RuntimeError(error_msg)

    def get_memory_usage(self):
        """Returns current process memory usage in MB (cross-platform)"""
        try:
            import psutil
            process = psutil.Process(os.getpid())
            return process.memory_info().rss / 1024 / 1024
        except ImportError:
            return 0

    def log_result(self, data):
        with open(LOG_FILE, "a", encoding="utf-8") as f:
            f.write(json.dumps(data, ensure_ascii=False) + "\n")

    def debug_log(self, message: str, data: dict = None):
        """
        Log detailed debug info to debug log file.
        
        Args:
            message: Log message
            data: Optional data dictionary
        """
        timestamp = time.strftime("%Y-%m-%d %H:%M:%S")
        log_entry = f"[{timestamp}] {message}\n"
        
        if data:
            # Format data, truncate and escape long strings
            formatted_data = {}
            for key, value in data.items():
                if isinstance(value, str):
                    # Show first 500 chars, escape control chars
                    if len(value) > 500:
                        formatted_data[key] = value[:500] + f"... (truncated, total length: {len(value)})"
                    else:
                        formatted_data[key] = value
                    # Show hex for control chars
                    control_chars = []
                    for i, char in enumerate(value[:200]):  # Check first 200 chars only
                        code = ord(char)
                        if code < 32 and code not in (9, 10, 13):  # Exclude allowed
                            control_chars.append(f"pos_{i}:0x{code:02X}")
                    if control_chars:
                        formatted_data[f"{key}_control_chars"] = control_chars[:10]  # Show first 10
                else:
                    formatted_data[key] = value
            
            log_entry += json.dumps(formatted_data, ensure_ascii=False, indent=2) + "\n"
        
        log_entry += "-" * 80 + "\n"
        
        try:
            with open(DEBUG_LOG_FILE, "a", encoding="utf-8") as f:
                f.write(log_entry)
        except Exception as e:
            print(f"[WARN] Failed to write debug log: {e}")

    def _parse_entities_json(self, output: str, target_entities_list: list, attempt: int, max_retries: int) -> list:
        """
        Robust JSON parsing with multiple recovery strategies for LLM outputs.
        """
        # First cleanup: remove markdown
        clean_output = output.replace("```json", "").replace("```", "").strip()
        
        # Debug: 记录清理 markdown 后的内容
        self.debug_log(
            "After Markdown Cleanup",
            {
                "clean_output": clean_output,
                "clean_output_length": len(clean_output)
            }
        )
        
        # Clean invalid control characters (Fail Fast: JSON standard compliance)
        clean_output_before_control_clean = clean_output
        clean_output = clean_json_control_chars(clean_output)
        
        # Debug: 记录清理控制字符后的内容
        if clean_output != clean_output_before_control_clean:
            self.debug_log(
                "After Control Character Cleanup",
                {
                    "before_length": len(clean_output_before_control_clean),
                    "after_length": len(clean_output),
                    "cleaned_output": clean_output
                }
            )
        
        # Robust cleanup for common LLM JSON errors:
        # 1. Strip noise before and after JSON
        # Find first opening bracket [ and last closing bracket ]
        first_bracket = clean_output.find('[')
        last_bracket = clean_output.rfind(']')
        if first_bracket != -1 and last_bracket != -1 and last_bracket > first_bracket:
            clean_output = clean_output[first_bracket:last_bracket+1]
        elif last_bracket != -1:
            # Fallback: only clean after last bracket
            clean_output = clean_output[:last_bracket+1]
            
        # 2. Try simple load
        if not clean_output:
            return []

        try:
            entities = json.loads(clean_output, strict=False)
            self.debug_log("JSON Parse Success", {"entities_count": len(entities)})
            return entities

        except json.JSONDecodeError as json_err:
            # Debug: 记录 JSON 解析错误的详细信息
            error_pos = getattr(json_err, 'pos', None)
            error_lineno = getattr(json_err, 'lineno', None)
            error_colno = getattr(json_err, 'colno', None)
            
            # 提取错误位置附近的上下文
            context_start = max(0, (error_pos or 0) - 50)
            context_end = min(len(clean_output), (error_pos or 0) + 50)
            error_context = clean_output[context_start:context_end] if clean_output else ""
            
            self.debug_log(
                f"JSON Parse Error (Attempt {attempt+1})",
                {
                    "error_message": str(json_err),
                    "error_pos": error_pos,
                    "error_lineno": error_lineno,
                    "error_colno": error_colno,
                    "error_context": error_context,
                    "clean_output": clean_output,
                    "clean_output_length": len(clean_output),
                    "clean_output_repr": repr(clean_output[:500])
                }
            )
            
            # Fallback Strategy: Enhanced Regex extraction for malformed JSON
            try:
                self.debug_log("Trying Enhanced Regex Recovery")
                # 更强大的正则：匹配 {"text": "...", "label": "..."}
                # 考虑到 text 内部可能包含未转义的双引号，我们使用非贪婪匹配，
                # 并假设 "label" 之前必定有 "text" 结束的模式
                # 1. 提取所有可能的 JSON 对象块
                obj_pattern = r'\{\s*"text":\s*"(.*?)",\s*"label":\s*"(.*?)"\s*\}'
                matches = re.findall(obj_pattern, clean_output, re.DOTALL)
                
                if not matches:
                    # 2. 如果标准提取失败，尝试更宽松的正则
                    # 匹配 "text": "...", "label": "..." 结构，允许 text 中有更多杂质
                    loose_pattern = r'"text":\s*"(.*?)",\s*"label":\s*"(.*?)"'
                    matches = re.findall(loose_pattern, clean_output, re.DOTALL)
                
                if matches:
                    recovered_entities = []
                    for m in matches:
                        text_val = m[0].strip()
                        label_val = m[1].strip()
                        # 处理可能的末尾引号残留
                        if text_val.endswith('"'): text_val = text_val[:-1]
                        if label_val.endswith('"'): label_val = label_val[:-1]
                        
                        recovered_entities.append({
                            "text": clean_json_control_chars(text_val),
                            "label": clean_json_control_chars(label_val)
                        })
                    
                    if recovered_entities:
                        self.debug_log("Regex Recovery Success", {"count": len(recovered_entities)})
                        return recovered_entities
                
                # 3. 如果还是没有匹配，尝试最后一种可能：LLM 只返回了数组
                if clean_output.strip().startswith('[') and clean_output.strip().endswith(']'):
                    # 也许是 ["Entity1", "Entity2"] 格式？
                    array_pattern = r'"(.*?)"'
                    array_matches = re.findall(array_pattern, clean_output)
                    if array_matches and len(array_matches) > 1:
                        # 尝试将其转换为默认标签的实体列表
                        recovered_entities = [{"text": m, "label": target_entities_list[0]} for m in array_matches]
                        self.debug_log("Array-style Recovery Success", {"count": len(recovered_entities)})
                        return recovered_entities

                raise ValueError(f"All JSON recovery strategies failed. Error: {json_err}")
                            
            except Exception as e:
                self.debug_log(
                    f"Nested JSON Fix Failed (Attempt {attempt+1})",
                    {
                        "error": str(e),
                        "error_type": type(e).__name__
                    }
                )
                raise ValueError(f"Nested JSON fix failed: {e}")

    def extract_entities(self, text, target_entities_list, max_retries=5):
        """
        Extract entities using LLM with retry mechanism.
        target_entities_list: list of strings, e.g. ["company", "person"]
        """
        if not text or not text.strip():
            return [], 0, 0, 0 # entities, duration, tokens, tps

        # Construct system prompt dynamically based on user config
        entities_str = ", ".join(target_entities_list)
        
        system_prompt = (
            f"You are a professional document entity extraction assistant. Please extract sensitive entities from the following text for anonymization:\n"
            f"Entity types to identify: {entities_str}.\n"
            f"Please return ONLY in strict JSON array format, without any explanation.\n"
            f"Format example: [{{\"text\": \"John Doe\", \"label\": \"Person Name\"}}].\n"
            f"**Important Rules**:\n"
            f"1. **Label Alignment**: The 'label' field in JSON must strictly use the specified type names above (e.g.: '{target_entities_list[0]}'), do NOT use other languages or translate.\n"
            f"2. **Bilingual Terms**: If an entity contains bilingual terms (e.g.: 'English Term (Chinese Term)'), treat it as a single entity, do NOT split.\n"
            f"3. **Faithful to Text**: Extract entities exactly as they appear in the text, do not miss characters.\n"
            f"4. **Exclude General Terms**: Strictly exclude general terms (like 'Agreement', 'Director', 'Party A', 'The Company', etc.), extract only specific proper nouns.\n"
            f"5. If no entities are found, return an empty array []."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Text:\n{text} /no_think"}
        ]

        for attempt in range(max_retries):
            start_time = time.time()
            mem_before = self.get_memory_usage()

            try:
                response = self.llm.create_chat_completion(
                    messages=messages,
                    max_tokens=1024, # Increased to handle potentially dense paragraphs
                    temperature=0,
                    stop=["<|im_end|>", "<|endoftext|>"]
                )
                
                end_time = time.time()
                mem_after = self.get_memory_usage()
                
                duration = end_time - start_time
                output = response['choices'][0]['message']['content'].strip()
                tokens = response['usage']['completion_tokens']
                tps = tokens / duration if duration > 0 else 0

                # Debug: 记录原始 LLM response
                self.debug_log(
                    f"LLM Response (Attempt {attempt+1}/{max_retries})",
                    {
                        "raw_output": output,
                        "raw_output_length": len(output),
                        "raw_output_repr": repr(output[:500]),  # 显示前500字符的repr形式
                        "tokens": tokens,
                        "tps": tps
                    }
                )

                # Parse JSON using robust method
                entities = self._parse_entities_json(output, target_entities_list, attempt, max_retries)
                
                # Log trace on success
                self.log_result({
                    "timestamp": time.strftime("%Y-%m-%d %H:%M:%S"),
                    "duration_sec": duration,
                    "tokens": tokens,
                    "tps": tps,
                    "memory_mb": mem_after,
                    "entities": entities
                })
                
                return entities, duration, tokens, tps

            except Exception as e:
                print(f"[WARN] Extraction Attempt {attempt+1}/{max_retries} failed: {e}")
                if attempt == max_retries - 1:
                    # Final attempt failed
                    raise RuntimeError(f"LLM Inference failed after {max_retries} attempts: {e}")
                else:
                    # Wait a bit before retrying
                    time.sleep(1)
        
        return [], 0, 0, 0

    def _iter_all_paragraphs(self, doc):
        """
        Recursive generator to yield ALL paragraphs in the document,
        including nested tables, headers, footers, etc.
        """
        # 1. Main Document Body
        for p in doc.paragraphs:
            yield p

        # 2. Main Tables (Recursive)
        for table in doc.tables:
            yield from self._iter_table_paragraphs(table)

        # 3. Sections (Headers & Footers)
        for section in doc.sections:
            # Headers - Iterate all 3 types (Default, First Page, Even Page)
            yield from self._iter_header_footer_paragraphs(section.header)
            yield from self._iter_header_footer_paragraphs(section.first_page_header)
            yield from self._iter_header_footer_paragraphs(section.even_page_header)
            
            # Footers - Iterate all 3 types
            yield from self._iter_header_footer_paragraphs(section.footer)
            yield from self._iter_header_footer_paragraphs(section.first_page_footer)
            yield from self._iter_header_footer_paragraphs(section.even_page_footer)
            
    def _iter_table_paragraphs(self, table):
        for row in table.rows:
            for cell in row.cells:
                for p in cell.paragraphs:
                    yield p
                # Nested tables
                for nested_table in cell.tables:
                    yield from self._iter_table_paragraphs(nested_table)

    def _iter_header_footer_paragraphs(self, header_footer):
        if header_footer is None:
            return
        try:
            for p in header_footer.paragraphs:
                yield p
            for table in header_footer.tables:
                yield from self._iter_table_paragraphs(table)
        except Exception:
            # Some headers might be empty or malformed
            pass

    def remove_metadata(self, doc):
        """
        Sanitize document properties to remove sensitive metadata.
        """
        core_props = doc.core_properties
        core_props.author = "Anonymized"
        core_props.last_modified_by = "Anonymized"
        core_props.company = "Anonymized"
        core_props.comments = "Metadata removed by Anonymizer"
        core_props.title = "Anonymized Document"
        
        # Note: Removing Comments nodes requires XML editing which is complex.
        # For now, we clean the standard properties.

    def reflect_and_filter_entities(self, candidate_entities, entity_types):
        """
        Reflect on the collected entities to filter out false positives and ensure sensitivity.
        """
        if not candidate_entities:
            return []

        unique_candidates = sorted(list(set(candidate_entities)))
        entities_str = ", ".join(entity_types)
        candidates_str = json.dumps(unique_candidates, ensure_ascii=False)

        system_prompt = (
            f"You are a document compliance auditor. Your task is to review the candidate entity list below based on reflection principles, doing only two things:\n"
            f"1. For entities you believe should be KEPT, include them in the final output;\n"
            f"2. For entities you believe are NOT sensitive (should be removed), exclude them.\n\n"
            f"Note: You can ONLY filter the list, do NOT add or rewrite entities, do NOT modify content.\n"
            f"Target Entity Types: {entities_str}.\n\n"
            f"Strictly Execute:\n"
            f"(1) Negative Filter: Remove common words, general terms, positions, pronouns, etc. (e.g. 'Director', 'Manager', 'The Company', 'Party A', 'Agreement', 'China', 'United States'), unless part of a specific proper noun.\n"
            f"(2) Positive Filter: Keep all specific proper nouns belonging to target types (e.g. specific names, company names).\n\n"
            f"Output Format: Return ONLY the final filtered JSON string array, e.g. [\"Entity1\", \"Entity2\"], no explanation, no markdown, no comments."
        )

        messages = [
            {"role": "system", "content": system_prompt},
            {"role": "user", "content": f"Candidate List to Review:\n{candidates_str}"}
        ]

        try:
            response = self.llm.create_chat_completion(
                messages=messages,
                max_tokens=2048,
                temperature=0,  # Low temperature for strict logic
                stop=["<|im_end|>", "<|endoftext|>"]
            )
            output = response['choices'][0]['message']['content'].strip()
            print(output)
            clean_output = output.replace("```json", "").replace("```", "").strip()
            # Clean invalid control characters (Fail Fast: JSON standard compliance)
            clean_output = clean_json_control_chars(clean_output)
            if not clean_output:
                return []
                
            final_list = json.loads(clean_output, strict=False)
            if isinstance(final_list, list):
                return [str(e) for e in final_list]
            return []
            
        except Exception as e:
            print(f"Reflection failed: {e}")
            # Fallback: return original list if reflection fails (Fail Safe? Or Fail Fast?)
            # Given user rule "Fail Fast", maybe we should log and return original or raise?
            # But reflection is an optimization. Returning original is safer than crashing 
            # the whole process after spending minutes extracting.
            # I will return the original list but log the error.
            return unique_candidates

    def process_docx(self, input_path, entity_types, mask_template, iterations=2, progress_callback=None):
        """
        Process the DOCX file iteratively for deeper anonymization.
        Wrapper around _process_single_pass to handle multi-pass logic.
        """
        if not os.path.exists(input_path):
            raise FileNotFoundError(f"Input file not found: {input_path}")
        
        current_input_path = input_path
        final_output_path = ""
        
        filename, ext = os.path.splitext(input_path)
        # Final output name format
        final_output_path = f"{filename}_anonymized{ext}"
        
        # Accumulate all entities across all passes
        cumulative_entities = []
        seen_entity_texts = set()
        
        for i in range(1, iterations + 1):
            is_last_pass = (i == iterations)
            
            # For intermediate passes, use a temporary file
            if is_last_pass:
                target_output_path = final_output_path
            else:
                target_output_path = f"{filename}_temp_pass_{i}{ext}"
            
            def pass_callback(current, total, stats):
                if progress_callback:
                    phase = stats.get("phase", "Processing")
                    stats["phase"] = f"Pass {i}/{iterations}: {phase}"
                    
                    # If this is a 'Done' update for an intermediate pass, 
                    # we don't want the UI to clear/show yet unless it's the very last pass
                    # OR we want it to show cumulative. Let's send cumulative.
                    if "Done" in phase or "完成" in phase:
                        pass_ents = stats.get("recent_entities", [])
                        for ent in pass_ents:
                            if ent["text"] not in seen_entity_texts:
                                cumulative_entities.append(ent)
                                seen_entity_texts.add(ent["text"])
                        stats["recent_entities"] = cumulative_entities
                        
                    progress_callback(current, total, stats)

            try:
                # Run the pass
                generated_file, pass_final_entities_with_labels = self._process_single_pass(
                    current_input_path, 
                    target_output_path, 
                    entity_types, 
                    mask_template, 
                    progress_callback=pass_callback
                )
                
                # Setup for next pass
                if not is_last_pass:
                    if i > 1:
                        try:
                            os.remove(current_input_path)
                        except OSError:
                            pass
                    current_input_path = generated_file
                else:
                    if iterations > 1:
                         try:
                            os.remove(current_input_path)
                         except OSError:
                            pass

            except Exception as e:
                raise RuntimeError(f"Pass {i} failed: {e}")

        return final_output_path

    def _process_single_pass(self, input_path, output_path, entity_types, mask_template, progress_callback=None):
        """
        Process the DOCX file: Scan -> Reflect -> Replace (Single Pass).
        """
        doc = Document(input_path)
        
        # Clean Metadata first
        self.remove_metadata(doc)
        
        # 1. Collect ALL translatable elements
        all_elements = list(self._iter_all_paragraphs(doc))
        all_elements = [p for p in all_elements if p.text.strip()]
        total_elements = len(all_elements)

        # --- Phase 1: Extract Entities (Scan) ---
        MAX_CHUNK_CHARS = 2000 
        chunk_text_buffer = ""
        
        raw_candidates = []
        entity_map = {} # text -> label mapping
        processed_count = 0

        # Helper to process buffer
        def process_buffer(text):
            if not text.strip(): 
                return [], 0, 0, 0
            ents, dur, toks, tps = self.extract_entities(text, entity_types)
            # Update mapping
            for e in ents:
                entity_map[e['text']] = e['label']
            return [e['text'] for e in ents], toks, tps, dur

        for i, para in enumerate(all_elements):
            para_text = para.text
            
            if chunk_text_buffer and (len(chunk_text_buffer) + 1 + len(para_text) > MAX_CHUNK_CHARS):
                found_texts, toks, tps, dur = process_buffer(chunk_text_buffer)
                raw_candidates.extend(found_texts)
                
                processed_count += 1 
                
                if progress_callback:
                     current_idx = i
                     progress_callback(current_idx, total_elements, {
                        "phase": "Scanning",
                        "tps": tps,
                        "memory": self.get_memory_usage(),
                        "recent_entities": []
                     })
                
                chunk_text_buffer = para_text
            else:
                if chunk_text_buffer:
                    chunk_text_buffer += "\n" + para_text
                else:
                    chunk_text_buffer = para_text

        # Process remaining buffer
        if chunk_text_buffer:
            found_texts, toks, tps, dur = process_buffer(chunk_text_buffer)
            raw_candidates.extend(found_texts)
            if progress_callback:
                progress_callback(total_elements, total_elements, {
                    "phase": "Scanning",
                    "tps": tps, 
                    "memory": self.get_memory_usage(), 
                    "recent_entities": []
                })

        # --- Phase 2: Reflect & Filter ---
        if progress_callback:
            progress_callback(total_elements, total_elements, {
                "phase": "Reflecting",
                "tps": 0,
                "memory": self.get_memory_usage(),
                "recent_entities": []
            })
            
        final_entities = self.reflect_and_filter_entities(raw_candidates, entity_types)
        final_entities.sort(key=len, reverse=True)

        # --- Phase 3: Replace (Execute) ---
        replacement_count = 0
        for para in all_elements:
            for entity_text in final_entities:
                if entity_text in para.text:
                    label = entity_map.get(entity_text, "ENTITY")
                    mask = mask_template.format(label=label.upper()) if "{label}" in mask_template else mask_template
                    if self._replace_run_text_surgical(para, entity_text, mask):
                        replacement_count += 1
        
        doc.save(output_path)
        
        # Build final entities with labels for this pass
        pass_final_with_labels = [{"text": e, "label": entity_map.get(e, "ENTITY")} for e in final_entities]

        # Final stats for this pass
        if progress_callback:
             progress_callback(total_elements, total_elements, {
                "phase": "Pass Done",
                "tps": 0,
                "memory": self.get_memory_usage(),
                "recent_entities": pass_final_with_labels,
                "replacement_count": replacement_count
             })

        return output_path, pass_final_with_labels

    def _replace_run_text_surgical(self, paragraph, old_text, new_text):
        """
        Surgical replacement that preserves formatting even across runs.
        Repeats until all instances of old_text in paragraph are replaced.
        """
        replaced_any = False
        
        # Keep replacing as long as the text exists in the paragraph
        # Safety limit to prevent infinite loops (e.g. if replacement contains search term)
        loop_limit = 100 
        loop_count = 0
        
        while old_text in paragraph.text and loop_count < loop_limit:
            loop_count += 1
            
            # 1. Simple Case: Text is fully inside one run
            simple_replaced = False
            for run in paragraph.runs:
                if old_text in run.text:
                    run.text = run.text.replace(old_text, new_text)
                    simple_replaced = True
                    replaced_any = True
                    # Don't break here, keep checking other runs? 
                    # No, if we modified a run, paragraph.text changes, so better restart loop
                    break 
            
            if simple_replaced:
                continue

            # 2. Hard Case: Text spans multiple runs
            full_text = paragraph.text
            start_index = full_text.find(old_text)
            if start_index == -1:
                break # Should not happen given while condition

            end_index = start_index + len(old_text)
            
            # Iterate runs to map character offsets
            current_idx = 0
            runs_to_modify = []
            
            for run in paragraph.runs:
                run_len = len(run.text)
                run_start = current_idx
                run_end = current_idx + run_len
                
                # Check overlap
                if run_end > start_index and run_start < end_index:
                    # Calculate overlap
                    overlap_start = max(run_start, start_index)
                    overlap_end = min(run_end, end_index)
                    
                    # We need to replace the part of run.text that overlaps with old_text
                    # relative to run
                    rel_start = overlap_start - run_start
                    rel_end = overlap_end - run_start
                    
                    runs_to_modify.append((run, rel_start, rel_end))
                
                current_idx += run_len
            
            if not runs_to_modify:
                # Fail Fast Log?
                print(f"[WARN] Text '{old_text}' found in para but run mapping failed.")
                break

            replaced_any = True
            
            # Apply replacement to runs
            first_run, rel_start, rel_end = runs_to_modify[0]
            
            # First Run gets the mask
            # Careful: if first run is "Hello [Start", we want "Hello [MASK]"
            first_run.text = first_run.text[:rel_start] + new_text
            
            # Middle runs (fully consumed)
            for i in range(1, len(runs_to_modify) - 1):
                run, _, _ = runs_to_modify[i]
                run.text = ""
                
            # Last Run (if distinct from first)
            if len(runs_to_modify) > 1:
                last_run, last_rel_start, last_rel_end = runs_to_modify[-1]
                # We just want the suffix of the last run
                last_run.text = last_run.text[last_rel_end:]
        
        return replaced_any

    def _process_chunk_and_replace(self, text, paragraphs, entity_types, mask_template):
        try:
            entities, _, _, _ = self.extract_entities(text, entity_types)
        except Exception as e:
            raise RuntimeError(f"Error processing chunk: {e}")

        if not entities:
            return []

        # Sort: Longest first
        entities.sort(key=lambda x: len(x['text']), reverse=True)

        for ent in entities:
            text_to_replace = ent['text']
            label = ent['label'].upper()
            
            if "{label}" in mask_template:
                mask = mask_template.format(label=label)
            else:
                mask = mask_template

            # Attempt replacement in each paragraph
            # Note: This logic handles cases where entity is fully inside one para (even if across runs).
            # It does NOT handle entity split across two paragraphs (e.g. page break).
            # Solving page-break splits requires merging paragraphs which destroys doc structure.
            # We accept this limitation for now, but the Run-level fix handles 99% of formatting issues.
            for para in paragraphs:
                if text_to_replace in para.text:
                    success = self._replace_run_text_surgical(para, text_to_replace, mask)
                    if not success:
                        print(f"[FAIL] Could not replace '{text_to_replace}' in paragraph: {para.text[:50]}...")
        
        return entities

