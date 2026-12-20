# Compose, deliver and revisit messages

## Compose and send

Preserve a draft per conversation and make the intended recipient visible. Keep the send shortcut distinct from line breaks and text composition. Allow removing a mention, reply target or attachment without losing the text. Distinguish an upload from message delivery. Give each pending message a local identity, reconcile server echoes and retry the same delivery only when safe. Announce failures beside the message.

## Follow a thread

Pair the latest permitted excerpt with sender, time and unread state. Use a neutral placeholder for unavailable content. Reveal reply context by identity and provide a way back. Group adjacent messages without losing sender or timestamp semantics. Anchor history during prepend and offer a jump to new messages during manual reading. Keep edit, delete and reaction state consistent across excerpts and the source. Expose actions to keyboard and touch users.

## Handle a generated response

Display incomplete content as such. Associate each update with its active turn and ignore late events after cancellation. Let users stop, retain partial output and distinguish retry from a new version. Keep citations attached to the version they support. Show the referenced passage and a route back. Avoid forcing scroll or announcing every token. Check simultaneous turns, source failures and navigation before completion.

## Keep a composer available

Give the conversation a bounded height with a flexible history region that can shrink and a separate composer track at the lower edge. Let the draft grow up to a useful cap before scrolling it internally. Account for the visible viewport and safe areas. Ensure the latest message and all send controls remain reachable.

Follow new content only when the reader is at the live edge. Otherwise preserve the current anchor as the composer grows and offer a jump to new messages. Check opening and dismissing the keyboard, multiline paste, attachment preview and rotation.

## Read a thread in context

Associate author name and role with each reply. Order by stable timestamps. For a bounded preview show the requested number of latest replies in reading order and disclose the remaining count. Reveal older context without moving the active message.

## Compose and send safely

Key drafts by account and conversation. Resolve mentions to stable recipients. Give composition and suggestion selection priority over send shortcuts. Show an explicit send action and pending status. Preserve unsent text and reconcile retries before clearing.

## Edit the prior message

Only recall an eligible prior message when the input is empty. Show the author and edit target. Preserve any unsent draft separately. Confirm changes explicitly. Cancel or Escape leaves the original untouched and restores the composer without sending.
