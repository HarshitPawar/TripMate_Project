
from app.agent.agent_service import run_tripmate


def main():
    print("\n========== TRIPMATE AI AGENT ==========")
    print("Type 'exit' to stop.\n")

    while True:
        query = input("\nYou: ").strip()

        if query.lower() in ("exit", "quit"):
            print("\nTripMate: Happy travels!")
            break

        if not query:
            print("Please enter a question.")
            continue

        try:
            result = run_tripmate(query)

            print("\n========== EXECUTION TRACE ==========")

            if not result["trace"]:
                print("No tools were called.")

            for event in result["trace"]:
                if event["event"] == "tool_selected":
                    print(f"\nTool selected: {event['tool']}")
                    print(f"Arguments: {event['arguments']}")

                elif event["event"] == "tool_result":
                    print(f"Tool completed: {event['tool']}")
                    print(f"Result: {event['result']}")

            print("\n========== TRIPMATE RESPONSE ==========")
            print(result["answer"])
            print("\n========== REQUEST DETAILS ==========")
            print("Request ID:", result["request_id"])
            print("Status:", result["status"])
            print("Duration:", result["duration_ms"], "ms")

            print("\nTools used:", result["tools_used"])

        except (ValueError, RuntimeError) as error:
            print(f"\nTripMate Error: {error}")
        


if __name__ == "__main__":
    main()
