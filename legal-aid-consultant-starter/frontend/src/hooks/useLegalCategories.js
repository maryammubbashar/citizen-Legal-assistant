import { useCallback, useEffect, useState } from 'react';
import { legalCategories as fallbackCategories } from '../data/Legalcategories';
import { getLegalCategories } from '../services/api';

function localizedFallback(language) {
  return fallbackCategories.map((category) => ({
    ...category,
    label: category.labels[language] || category.labels.en,
  }));
}

export default function useLegalCategories(language = 'en') {
  const [categories, setCategories] = useState(() => localizedFallback(language));
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      setCategories(await getLegalCategories(language));
    } catch (requestError) {
      setCategories(localizedFallback(language));
      setError(requestError.message || 'Could not load legal categories.');
    } finally {
      setLoading(false);
    }
  }, [language]);

  useEffect(() => {
    load();
  }, [load]);

  return { categories, loading, error, retry: load };
}
