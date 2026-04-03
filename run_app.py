from build_index import run_indexing
from get_completions import get_completions


def run():
    """The main application loop for user interaction."""

    # Run indexing live. Corrected path to use capital 'A'
    sentence_store, inverted_index = run_indexing("students_materials/Archive")

    if sentence_store is None:
        return  # Exit if something went wrong during indexing

    print("\n--- Setup complete. You can now search. ---")

    while True:
        # Get the entire query from the user at once.
        query = input("Enter your search query (or '#' to reset, Enter to exit): ")

        # Exit condition
        if not query:
            print("Exiting application. Goodbye!")
            break

        # Handle the reset command
        if query == '#':
            print("Input reset. Ready for new search.")
            continue

        # If the user entered text, run the search.
        if query:
            completions = get_completions(query, sentence_store, inverted_index)

            # Print the results
            print("\n--- Top 5 Completions ---")
            if completions:
                for i, result in enumerate(completions, 1):
                    print(f"{i}. {result.completed_sentence} (Score: {result.score})")
                    print(f"   Source: {result.source_text}, Line: {result.offset}\n")
            else:
                print("No completions found.")
            print("-------------------------\n")


if __name__ == '__main__':
    run()