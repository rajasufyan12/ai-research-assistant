from tools import search_web
import json
import re
from gemini import ask_gemini

def research_agent(question):
    
    response = search_web(question)
    results = response["results"]
    sources = []
    valid_source_ids = []


    for index,result in enumerate(results,start=1):
        score = result["score"]
        if score < 0.70:
            continue
        title = result["title"]
        url = result["url"]
        content = result["content"]
        article = {
            "source_id": index,
            "title": title,
            "url": url,
            "content": content
        }
        sources.append(article)
        valid_source_ids.append(index)

    sources_text = json.dumps(sources, indent=2,ensure_ascii = False)    

    

 
    prompt = f"""
    Research question: {question}

    Search Results: {sources_text}

    Instructions:
        Analyze the provided search results and write a well-structured research report.

        1. Cite claims using the supplied source IDs, such as [1] or [2].
        2. Every citation ID must match the source_id of the corresponding search result.
        3. Only cite sources that directly support the claim.
        4. Include the matching source title and exact URL in the Sources section.
        5. Use only the supplied sources.
        6. Never invent source IDs, titles, or URLs.
        7. The Sources section must list every source using its exact source_id from the search results. Do not renumber sources.
        Sources section formatting:
        1. Put each source on a separate line.
        2. Use this exact format:
        [1] Source title - URL
        3. Leave a blank line between source entries.
        4. Preserve the exact source IDs, titles and URLs.
        5. Do not combine multiple sources on one line.
        Use a clear Markdown structure with headings, paragraphs and bullet points.
"""
    return prompt,valid_source_ids,sources

def validate_citations(response,valid_source_ids):

    part = response.split("Sources:")
    report_body = part[0]
    citation_groups = re.findall(r"\[.*?\]",report_body)
    citations = []

    for group in citation_groups:
        numbers = re.findall(r"\d+",group)
        citations.extend(numbers)

    used_source_ids = set(map(int,citations))
    invalid_citations = used_source_ids - set(valid_source_ids)
    unused_sources = set(valid_source_ids) - used_source_ids
    
        
    if invalid_citations:
        print(f"invalid_citations: {invalid_citations}")
    else:
        print("all citations are valid")

    if unused_sources:
        print(f"unused_sources: {unused_sources}")
    else:
        print("all provided sources are used")

    if invalid_citations or not used_source_ids:
        is_valid = False
    else:
        is_valid = True

    return is_valid,invalid_citations

def create_correction_prompt(response,valid_source_ids,invalid_citations,sources):
    sources_text = json.dumps(sources,indent=2,ensure_ascii=False)

    correction_prompt = f"""
This is the original research report:
{response}

These are the valid source IDs:
{valid_source_ids}

These are the invalid citations:
{invalid_citations}

These are the original search results:
{sources_text}

Instructions:
1. Check the provided search results and replace invalid citations only with valid source IDs that directly support the relevant claims.
2. If no supplied source supports a claim, rewrite or remove that claim rather than inventing a citation.
3. Use only the source IDs and URLs provided in the original search results. Never create, modify, or invent source IDs, source titles, or URLs.
4. Preserve the original report's structure, headings, and useful information. Only modify claims or citations that need correction.
5. Remove unsupported claims or rewrite them using information supported by the supplied sources.
6. Return only the corrected research report.
"""
    return correction_prompt

def check_source_support(client, response, sources):
    sources_text = json.dumps(
        sources,
        indent=2,
        ensure_ascii=False
    )

    prompt = f"""
    You are a research fact-checking assistant.

    Evaluate each factual claim in the research report
    using only the supplied search results.

    Research report:
    {response}

    Original search results:
    {sources_text}

    Instructions:
    1. Evaluate factual claims individually.
    2. Identify claims directly supported by the supplied sources.
    3. Identify claims not supported by the supplied sources.
    4. Identify claims contradicted by the supplied sources.
    5. Do not assume a claim is true just because it has a citation.
    6. Do not treat the Sources section as factual claims.
    7. Do not invent information.
    8. Return only valid JSON. Do not use Markdown code fences.
    9. Every value must be a list of claim strings.

    Use exactly this JSON structure:
    {{
        "supported_claims": [],
        "unsupported_claims": [],
        "contradicted_claims": []
    }}
    """

    evaluation = ask_gemini(client, prompt)

    if evaluation is None:
        return None

    try:
        evaluation_data = json.loads(evaluation)

        required_keys = {
            "supported_claims",
            "unsupported_claims",
            "contradicted_claims"
        }

        if not isinstance(evaluation_data, dict):
            raise ValueError("Evaluation must be a JSON object.")

        if set(evaluation_data.keys()) != required_keys:
            raise ValueError("Missing or unexpected evaluation keys.")

        for key in required_keys:
            if not isinstance(evaluation_data[key], list):
                raise ValueError(f"{key} must be a list.")

            if not all(isinstance(claim, str) for claim in evaluation_data[key]):
                raise ValueError(f"Every item in {key} must be a string.")

        return evaluation_data

    except (json.JSONDecodeError, ValueError) as e:
        print(f"Invalid source evaluation: {e}")
        return None

    
def create_support_correction_prompt(response, sources, evaluation):

    sources_text = json.dumps(
        sources,
        indent=2,
        ensure_ascii=False
    )

    correction_prompt = f"""
    You are a research report correction assistant.

    Original research report:
    {response}

    Original search results:
    {sources_text}

    Source support evaluation:
    {json.dumps(evaluation, indent=2, ensure_ascii=False)}

    Instructions:
    1. Correct unsupported and contradicted claims.
    2. Remove claims that cannot be supported by the supplied sources.
    3. Use only information supported by the supplied sources.
    4. Preserve accurate information and the original report structure.
    5. Keep valid source IDs, titles and URLs unchanged.
    6. Do not invent sources, facts or citations.
    7. Return only the corrected research report.
    """

    return correction_prompt
