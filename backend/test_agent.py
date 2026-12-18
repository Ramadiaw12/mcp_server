

from agents.basic_agent import create_savia_agent


def main():
    agent = create_savia_agent()

    config = {
        "configurable": {
            "thread_id": "savia-conversation-001"
        }
    }

    # Premier message
    response1 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Je m'appelle Ramatoulaye."
                }
            ]
        },
        config=config,
    )

    print("\nSAVIA :", response1["messages"][-1].content)

    # Deuxième message dans la même conversation
    response2 = agent.invoke(
        {
            "messages": [
                {
                    "role": "user",
                    "content": "Comment est-ce que je m'appelle ?"
                }
            ]
        },
        config=config,
    )

    print("\nSAVIA :", response2["messages"][-1].content)


if __name__ == "__main__":
    main()
