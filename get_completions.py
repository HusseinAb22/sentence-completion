from normalize_text import normalize_text
from data_structure import AutoCompleteData
from scoring import find_best_match_in_sentence


def get_completions(user_input, sentence_store, inverted_index):
    """
    The final, high-performance version. Fixes the slowdown on common typo corrections.
    """
    clean_user_input = " ".join(normalize_text(user_input))
    if not clean_user_input:
        return []

    results = []
    input_words = clean_user_input.split()
    STOP_WORDS = {'a', 'an', 'the', 'is', 'in', 'it', 'of', 'for', 'on', 'with'}

    # <<< NEW: Use a set to track processed sentences for instant duplicate checks.
    processed_sentence_ids = set()

    # --- Phase 1: Perfect Match ---
    candidate_sets = [set(inverted_index.get(word, [])) for word in input_words]
    if all(candidate_sets):
        candidate_ids = candidate_sets[0].intersection(*candidate_sets[1:])
        for sentence_id in candidate_ids:
            # <<< CHANGED: Check for duplicates instantly.
            if sentence_id in processed_sentence_ids:
                continue

            file_path, line_num, original_sentence, normalized_sentence = sentence_store[sentence_id]
            if clean_user_input in normalized_sentence:
                score = len(clean_user_input) * 2
                results.append(AutoCompleteData(original_sentence, file_path, line_num, score))
                processed_sentence_ids.add(sentence_id)  # <<< CHANGED: Record the ID.

    if len(results) >= 5:
        results.sort(key=lambda item: (-item.score, item.completed_sentence))
        return results[:5]

    # --- Phase 2: Word-Level Typo Correction ---
    possible_queries = set()
    MAX_WORD_LEN_FOR_TYPO = 15
    for i, word in enumerate(input_words):
        if len(word) > MAX_WORD_LEN_FOR_TYPO or word in STOP_WORDS:
            continue
        # (Variation generation logic is the same)
        alphabet = 'abcdefghijklmnopqrstuvwxyz'
        variations = set()
        for j in range(len(word)): variations.add(word[:j] + word[j + 1:])
        for j in range(len(word)):
            for char in alphabet: variations.add(word[:j] + char + word[j + 1:])
        for j in range(len(word) + 1):
            for char in alphabet: variations.add(word[:j] + char + word[j:])
        for var in variations:
            if var in inverted_index:
                new_words = input_words[:i] + [var] + input_words[i + 1:]
                possible_queries.add(" ".join(new_words))

    for query in possible_queries:
        query_words = query.split()
        corrected_candidate_sets = [set(inverted_index.get(w, [])) for w in query_words]
        if not all(corrected_candidate_sets): continue

        corrected_candidate_ids = corrected_candidate_sets[0].intersection(*corrected_candidate_sets[1:])
        for sentence_id in corrected_candidate_ids:
            # <<< CHANGED: Check for duplicates instantly.
            if sentence_id in processed_sentence_ids:
                continue

            file_path, line_num, original_sentence, normalized_sentence = sentence_store[sentence_id]
            if query in normalized_sentence:
                score = len(query) * 2 - 2
                results.append(AutoCompleteData(original_sentence, file_path, line_num, score))
                processed_sentence_ids.add(sentence_id)  # <<< CHANGED: Record the ID.

    # Final sort and return
    results.sort(key=lambda item: (-item.score, item.completed_sentence))
    return results[:5]