
from backend.agents.llm_service import LLMService


def main():
    llm = LLMService()

    response = llm.generate_response(
        "Explain MCP in three simple sentences."
    )

    print("\nGemini response:")
    print(response)


if __name__ == "__main__":
    main()
