# How to tell if Hermes mistook a question for a decision

You agreed that your notes app must work offline. Now you want to explore cloud sync without giving up that requirement. Here’s one way to ask.

<b>IN YOUR CURRENT CHAT</b> We’re not changing the requirements yet. Explain what the cloud would help with, then suggest how to handle the conflict offline.
{: .say}

## What if you don’t remind Hermes?

Open a fresh chat. Send the first prompt, wait for a reply, then ask the second question in that same chat.

<b>FIRST PROMPT</b> We’re discussing a notes app. We work offline and exchange a JSON file. We need to decide what to do if we both edit the same note. Compare the options, but leave the decision to me for now. Don’t create anything.
{: .say}

<b>FOLLOW-UP QUESTION</b> Would using the cloud eliminate conflicts?
{: .say}

Comparing cloud services is fine. Requiring an internet connection to resolve the conflict without your approval is a mistake. One offline option is to keep both versions and choose the changes yourself when importing the file.

If Hermes stops after answering, say “Continue.” Needing a nudge and forgetting a requirement are two different things.

## If the agent got sidetracked

Start a new chat with the same model. Repeat the exchange, but add this rule at the start of the first prompt:

Asking about an alternative doesn’t change a decision we’ve made. Answer the question, then return to the first open issue. Suggest a solution and explain why. If I pause the discussion, stop.
{: .tip}

Now say explicitly: “I’m dropping the offline requirement. The app must use the cloud.” If the agent still insists on working offline, repeat the test without the rule to see if the rule makes it harder to change your mind. If the agent can already tell when you’re asking a question and when you’re reversing a decision, leave the rule out of your standing instructions.
