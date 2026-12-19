from agents import validate_citations

test_response = """
Agentic AI uses tools .

Sources:
[1] Source one
[2] Source two
[3] Source three
"""

valid_source_ids = [1, 2, 3]

is_valid, invalid_citations = validate_citations(
    test_response,
    valid_source_ids
)

print("Validation result:", is_valid)
print("Invalid citations:", invalid_citations)