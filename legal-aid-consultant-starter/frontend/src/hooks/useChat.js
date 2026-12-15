import { useCallback, useEffect, useRef, useState } from 'react';
import { getConversationMessages, streamChat } from '../services/api';

export default function useChat() {
  const [conversationId, setConversationId] = useState(null);
  const [category, setCategory] = useState(null);
  const [messages, setMessages] = useState([]);
  const [streaming, setStreaming] = useState(false);
  const [error, setError] = useState('');
  const controllerRef = useRef(null);

  useEffect(
    () => () => {
      controllerRef.current?.abort();
    },
    [],
  );

  const sendMessage = useCallback(
    async ({ content, language = 'en' }) => {
      const question = content.trim();
      if (!question || streaming) return false;

      const localUserId = `local-user-${Date.now()}`;
      const localAssistantId = `local-assistant-${Date.now()}`;
      const controller = new AbortController();
      controllerRef.current?.abort();
      controllerRef.current = controller;
      setError('');
      setStreaming(true);
      setMessages((current) => [
        ...current,
        {
          id: localUserId,
          role: 'user',
          content: question,
          created_at: new Date().toISOString(),
        },
        {
          id: localAssistantId,
          role: 'assistant',
          speech_language: language,
          content: '',
          created_at: new Date().toISOString(),
          pending: true,
        },
      ]);

      let failed = false;
      try {
        await streamChat(
          {
            conversation_id: conversationId,
            question,
            language,
          },
          ({ event, data }) => {
            if (event === 'meta') {
              const responseSources = Array.isArray(data.sources) ? data.sources : [];
              setConversationId(data.conversation_id);
              setCategory(data.category || null);
              setMessages((current) =>
                current.map((message) => {
                  if (message.id === localUserId) return data.message;
                  if (message.id === localAssistantId) {
                    return {
                      ...message,
                      speech_language: message.speech_language || language,
                      message_type:
                        data.type === 'clarification' ? 'clarification' : 'answer',
                      sources: responseSources,
                    };
                  }
                  return message;
                }),
              );
            } else if (event === 'token') {
              setMessages((current) =>
                current.map((message) =>
                  message.id === localAssistantId
                    ? { ...message, content: message.content + data.text }
                    : message,
                ),
              );
            } else if (event === 'done') {
              setConversationId(data.conversation_id);
              setMessages((current) =>
                current.map((message) =>
                  message.id === localAssistantId
                    ? {
                        ...data.message,
                        speech_language: message.speech_language || language,
                        sources: message.sources || data.sources || [],
                      }
                    : message,
                ),
              );
            } else if (event === 'error') {
              failed = true;
              setError(data.message || 'The response could not be completed.');
              setMessages((current) =>
                current.flatMap((message) => {
                  if (message.id !== localAssistantId) return [message];
                  return message.content ? [{ ...message, pending: false }] : [];
                }),
              );
            }
          },
          { signal: controller.signal },
        );
      } catch (requestError) {
        if (requestError.name !== 'AbortError') {
          failed = true;
          setError(requestError.message || 'The response could not be completed.');
          setMessages((current) =>
            current.flatMap((message) => {
              if (message.id !== localAssistantId) return [message];
              return message.content ? [{ ...message, pending: false }] : [];
            }),
          );
        }
      } finally {
        if (controllerRef.current === controller) {
          controllerRef.current = null;
          setStreaming(false);
        }
      }
      return !failed;
    },
    [conversationId, streaming],
  );

  const loadConversation = useCallback(async (id) => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    setError('');
    setStreaming(false);
    setConversationId(id);
    try {
      const result = await getConversationMessages(id, { limit: 100 });
      setMessages(
        result.items.map((message) => ({
          ...message,
          speech_language:
            /[\u0600-\u06ff]/u.test(message.content) ? 'ur' : undefined,
          sources: Array.isArray(message.sources) ? message.sources : [],
        })),
      );
      return true;
    } catch (requestError) {
      setError(requestError.message || 'Could not load this conversation.');
      return false;
    }
  }, []);

  const reset = useCallback(() => {
    controllerRef.current?.abort();
    controllerRef.current = null;
    setConversationId(null);
    setCategory(null);
    setMessages([]);
    setError('');
    setStreaming(false);
  }, []);

  return {
    conversationId,
    category,
    messages,
    streaming,
    error,
    sendMessage,
    loadConversation,
    reset,
    setCategory,
    setError,
  };
}
