import os
import sys

import anthropic

AGENT_ID = "agent_011CaC71xfuAriAqVbNtwbrn"
ENVIRONMENT_ID = "env_01EXnMZFje7fHXyKftvCf5RT"


def main() -> int:
    prompt = " ".join(sys.argv[1:]).strip() or "Hello!"

    client = anthropic.Anthropic()

    try:
        session = client.beta.sessions.create(
            agent=AGENT_ID,
            environment_id=ENVIRONMENT_ID,
        )
    except anthropic.APIError as e:
        print(f"Failed to create session: {e}", file=sys.stderr)
        return 1

    print(f"Session: {session.id}", file=sys.stderr)

    try:
        with client.beta.sessions.events.stream(session_id=session.id) as stream:
            client.beta.sessions.events.send(
                session_id=session.id,
                events=[
                    {
                        "type": "user.message",
                        "content": [{"type": "text", "text": prompt}],
                    }
                ],
            )

            for event in stream:
                if event.type == "agent.message":
                    for block in event.content:
                        if block.type == "text":
                            print(block.text, end="", flush=True)
                    print()
                elif event.type == "session.error":
                    print(f"\nSession error: {event}", file=sys.stderr)
                    return 1
                elif event.type == "session.status_terminated":
                    break
                elif event.type == "session.status_idle":
                    if getattr(event.stop_reason, "type", None) == "requires_action":
                        continue
                    break
    except anthropic.APIError as e:
        print(f"\nStream error: {e}", file=sys.stderr)
        return 1
    except KeyboardInterrupt:
        print("\nInterrupted.", file=sys.stderr)
        return 130

    return 0


if __name__ == "__main__":
    sys.exit(main())
