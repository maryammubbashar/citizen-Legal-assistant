export function getSourcesMessage(messages, selectedMessageId) {
  const selected = messages.find(
    (message) => message.id === selectedMessageId && message.role === 'assistant',
  );
  if (selected) return selected;
  return [...messages].reverse().find((message) => message.role === 'assistant') || null;
}

export function getCitationSelection(message, sourceId) {
  const source = message?.sources?.find((item) => String(item.id) === String(sourceId));
  if (!source) return null;
  return { messageId: message.id, sourceId: String(source.id) };
}
