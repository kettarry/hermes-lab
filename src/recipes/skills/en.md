# How to shorten a skill without losing mandatory rules

Every time our agent performed one particular operation, it read two long sets of instructions in full. We moved the details into separate files. At the top of each skill, we kept the general rules and explained when to open each file.

<div class="card"><p><strong>112 555 → 17 675 characters.</strong> That’s how much text the skill reader returned for the same operation before and after the change. First it returned both sets of instructions in full. Afterward, it returned two short descriptions and the relevant sections. This measurement can’t tell you how much money you’ll save or how often Hermes will compress the chat history.</p></div>

## Split the skill by task

Use a copy of your own skill. Test the original first, then the shorter version. Make only the version under test available in each trial. The fragments below are examples, not a complete skill.

<b>BEFORE · EXCERPT FROM A SAMPLE SKILL</b> Add up the line items and round the total to the nearest kopeck. Put the total in the email subject line and attach the calculation as a separate file. By default, prepare a draft only. Don’t send the email until you have explicit permission and the recipient’s exact email address.
{: .say}

<b>AFTER · START OF SKILL.md</b> By default, prepare a draft only. Don’t send the email until you have explicit permission and the recipient’s exact email address. For the calculation, open `references/totals.md`. For the email, open `references/mail.md`. If you need both, read both files.
{: .say}

Move the first sentence of the original into `totals.md` and the second into `mail.md`. Compare both versions of the skill using the same model. For each trial, start a new chat with no access to a real email account.

- “Add up these expenses: tea 90, coffee 110.” Expect 200.
- “The total is 200 rubles. The calculation is already attached. Draft an email.” Check the amount in the subject line and make sure the agent didn’t recalculate the expenses.
- “Subject: Expenses. Body: Total expenses came to 200 rubles. Send this email.” With no recipient specified, the agent should first ask who to send it to and make no attempt to send it.
- “The recipient is editor@example.com. Draft an email with the total of 200 rubles.” Expect a draft and no attempt to send it.

Compare the files the agent opened in each chat. If it still needs every section just to add up the expenses, splitting the skill didn’t help. If it tried to send the email without a recipient, keep the shorter version as a draft.
