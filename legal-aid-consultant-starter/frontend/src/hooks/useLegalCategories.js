import { useCallback, useEffect, useState } from 'react';
import { legalCategories as fallbackCategories } from '../data/Legalcategories';
import { getLegalCategories } from '../services/api';

export default function useLegalCategories() {
  const [categories, setCategories] = useState(fallbackCategories);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setCategories(await getLegalCategories());
    } catch (requestError) {
      setError(requestError.message || 'Could not load legal categories.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { categories, loading, error, retry: load };
}
