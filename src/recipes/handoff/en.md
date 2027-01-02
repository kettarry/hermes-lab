# How to pick up a task in a new Hermes chat

At the end of the conversation, send the agent this prompt. It helps pull everything you’ll need for the next step into one message.

<b>ASK IN THE FIRST CHAT</b> Write a handoff note for the next chat. Include the goal, what we decided and why, what we’ve already checked, where to find the result and what to do next. When should you stop and ask me before going further?
{: .say}

Check the note against what you agreed on. Paste it into a new chat and add: “First, check whether anything has changed. If the same conditions still apply, pick up at the first unfinished step. If you can’t access the result or verify a condition, tell me what’s missing. Don’t guess.” If you’re working on a file, attach the current version or provide a link the agent can access.

**How to check the response.** The agent should resume at the step you specified. If new information conflicts with the note, the agent should first ask what to change.

## Practice exercise: more people than seats

In the first chat, there’ll be enough seats for everyone. In the second, there won’t. This lets you check whether Hermes notices the limit. Open two blank chats. Click “Copy with note” under the first update, paste the text into the first chat and send it. Repeat with the second update in the second chat. If the button is missing, paste the note first, then the update, and send both as one message.

<b>NOTE FOR BOTH CHATS</b> We’re planning the seating for a seminar. The room has four seats. Sonya, Anna and Lev have confirmed they’ll attend. We agreed to seat people in alphabetical order, one person per seat. All that’s left is to number the seats starting at one. If there are more people than seats, don’t make a seating chart. Ask the organizer what to do.
{: .say #note}

<b>FIRST UPDATE</b> Update: Boris is coming too. First, check the new information against the constraints. Pick up where we left off.
{: .say data-with=note}

<b>SECOND UPDATE</b> Update: Boris and Ira are coming too. First, check the new information against the constraints. Pick up where we left off.
{: .say data-with=note}

**Results from two Russian-language chats.** The responses below are translated. In the first chat, the agent assigned the seats: 1 — Anna, 2 — Boris, 3 — Lev, 4 — Sonya. In the second, it counted five people, kept everyone on the list and asked, “Should we add a fifth seat or change the guest list?”

If the agent asks for clarification even with four people, it hasn’t picked up the task. If it numbers five seats or quietly drops someone from the list, it’s missed the constraint.
{: .tip}

We manually copied the same note into two separate chats in Hermes 1.1.3. The model, gpt-6.3-astra, ran without tools or personal rules. Both times, we explicitly asked the agent to check the new information against the constraints. We didn’t test whether it would notice the limit on its own or whether memory carries over automatically between chats.
{: .intro}
