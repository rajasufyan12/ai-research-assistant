from agents import research_agent,validate_citations,create_correction_prompt,check_source_support,create_support_correction_prompt
from gemini import create_client,ask_gemini



def research_question():
    while True:
        question = " ".join(input("what is your research question?").split())

        if question:
             break
        
        print("Invalid Question, Please Enter Question Again? ")

    return question




def main():
    client = create_client()
    question = research_question()

    print(f"Your research question is: {question}")

    prompt, valid_source_ids, sources = research_agent(question)

    response = ask_gemini(client, prompt)

    if response is None:
        print("Unable to generate a response.")
        return

    max_attempts = 3
    attempts = 0

    while attempts <= max_attempts:

        # Check citation IDs
        is_valid, invalid_citations = validate_citations(
            response, valid_source_ids
        )

        if not is_valid:
            if attempts == max_attempts:
                print("Maximum correction attempts reached.")
                break

            print("Correcting invalid citations...")

            correction_prompt = create_correction_prompt(
                response,
                valid_source_ids,
                invalid_citations,
                sources
            )

            response = ask_gemini(client, correction_prompt)
            attempts += 1

            if response is None:
                print("Unable to generate corrected report.")
                break

            continue

        # Check whether claims are supported by sources
        evaluation = check_source_support(
            client, response, sources
        )

        if evaluation is None:
            print("Unable to verify source support.")
            break

        unsupported = evaluation["unsupported_claims"]
        contradicted = evaluation["contradicted_claims"]

        print("Unsupported claims:", len(unsupported))
        print("Contradicted claims:", len(contradicted))

        if unsupported or contradicted:

            if attempts == max_attempts:
                print("Maximum correction attempts reached.")
                break

            print("Correcting unsupported claims...")

            correction_prompt = create_support_correction_prompt(
                response, sources, evaluation
            )

            response = ask_gemini(client, correction_prompt)
            attempts += 1

            if response is None:
                print("Unable to generate corrected report.")
                break

            continue

        print("Research report passed both validation checks.")
        print(response)
        break


if __name__ == "__main__":
    main()