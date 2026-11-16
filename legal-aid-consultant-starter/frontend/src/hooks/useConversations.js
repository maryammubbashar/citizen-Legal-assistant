import { useCallback, useEffect, useState } from 'react';
import { getConversations } from '../services/api';

export default function useConversations({ enabled = true } = {}) {
  const [conversations, setConversations] = useState([]);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const refresh = useCallback(async () => {
    if (!enabled) return;
    setLoading(true);
    setError('');
    try {
      const result = await getConversations({ limit: 50 });
      setConversations(result.items);
    } catch (requestError) {
      setError(requestError.message || 'Could not load conversations.');
    } finally {
      setLoading(false);
    }
  }, [enabled]);

  useEffect(() => {
    if (!enabled) {
      setLoading(false);
      return;
    }
    refresh();
  }, [enabled, refresh]);

  return { conversations, loading, error, refresh };
}
