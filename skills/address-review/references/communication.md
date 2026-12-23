# Communicate review dispositions

## Clarify what readers need

When a reviewer misunderstands the code, check what a future reader could infer from the same code and docs. If a scoped change would make the intent or invariant easier to discover, make it and explain it in the reply. Ask a focused question if the feedback remains unclear. See Michael Lynch’s [How to Make Your Code Reviewer Fall in Love with You](https://mtlynch.io/code-review-love/).

## Reply to the reviewer

Use the original inline thread for inline feedback. Address relevant follow-ups by quoting a short phrase or identifying the author if you can only reply to the thread root. For findings in the review body, use a timeline response linking to the review and identify the covered items. Use a direct reply where supported.

When the verified PR contains the proposed fix, a literal 👍 comment is enough for a straightforward correction. If the reviewer caught a subtle issue or gave a thoughtful explanation, briefly acknowledge what their contribution clarified or prevented. An emoji reaction alone leaves no reply. For an alternative fix, name the change and why it addresses the concern. For an existing fix or a declined finding, cite evidence. For an open question or blocker, explain what remains. If the fix is verified only locally, say so in the reply and mention any relevant validation limitation. Use concise, respectful wording.
