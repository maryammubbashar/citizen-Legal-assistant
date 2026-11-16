import { useCallback, useEffect, useState } from 'react';
import { getLanguages } from '../services/api';
import { languages as fallbackNames } from '../data/languages';

const languageCodes = {
  English: 'en',
  اردو: 'ur',
  Roman: 'ur-Latn',
  پنجابی: 'pa',
};

const fallbackLanguages = fallbackNames.map((name) => ({
  code: languageCodes[name],
  name,
}));

export default function useLanguages() {
  const [items, setItems] = useState(fallbackLanguages);
  const [loading, setLoading] = useState(true);
  const [error, setError] = useState('');

  const load = useCallback(async () => {
    setLoading(true);
    setError('');
    try {
      const languages = await getLanguages();
      setItems(
        languages.map((language) => ({
          ...language,
          name: language.code === 'ur-Latn' ? 'Roman' : language.name,
        })),
      );
    } catch (requestError) {
      setError(requestError.message || 'Could not load languages.');
    } finally {
      setLoading(false);
    }
  }, []);

  useEffect(() => {
    load();
  }, [load]);

  return { languages: items, loading, error, retry: load };
}
