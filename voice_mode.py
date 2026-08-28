#!/usr/bin/env python3

import os

from ai.voice import (
    listen,
    speak
)

from ai.model import ask_model


BANNER = r"""
     ██╗██╗███╗   ██╗██╗  ██╗
     ██║██║████╗  ██║╚██╗██╔╝
     ██║██║██╔██╗ ██║ ╚███╔╝
██   ██║██║██║╚██╗██║ ██╔██╗
╚█████╔╝██║██║ ╚████║██╔╝ ██╗
 ╚════╝ ╚═╝╚═╝  ╚═══╝╚═╝  ╚═╝

              JINX VOICE MODE
"""


def main():

    os.system("clear")

    print(BANNER)

    print(
        "Speak for up to 6 seconds."
    )

    print(
        "Press Ctrl+C to exit.\n"
    )

    speak(
        "Hello. I am Jinx. "
        "Voice mode is ready."
    )

    while True:

        try:

            text = listen()

            if not text:
                continue

            if text.lower().strip() in [
                "exit",
                "quit",
                "goodbye",
                "shut down",
                "shutdown"
            ]:

                speak(
                    "Goodbye."
                )

                break

            print(
                "\n[JINX] Thinking...\n"
            )

            response = ask_model(
                text
            )

            print(
                f"JINX: {response}\n"
            )

            speak(
                response
            )

        except KeyboardInterrupt:

            print(
                "\n\n[+] Voice mode stopped."
            )

            break

        except Exception as e:

            print(
                f"\n[VOICE MODE ERROR] {e}\n"
            )


if __name__ == "__main__":

    main()
