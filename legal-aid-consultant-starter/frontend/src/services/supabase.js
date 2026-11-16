import { createClient } from '@supabase/supabase-js';

let supabaseClient;
let sessionPromise;

export function getSupabaseClient() {
  if (supabaseClient) return supabaseClient;

  const url = import.meta.env.VITE_SUPABASE_URL;
  const anonKey = import.meta.env.VITE_SUPABASE_ANON_KEY;
  if (!url || !anonKey) {
    throw new Error('Supabase Auth is not configured. Set the frontend environment variables.');
  }

  supabaseClient = createClient(url, anonKey, {
    auth: {
      autoRefreshToken: true,
      detectSessionInUrl: true,
      persistSession: true,
    },
  });
  return supabaseClient;
}

export async function getAccessToken() {
  if (sessionPromise) return sessionPromise;

  sessionPromise = (async () => {
    const client = getSupabaseClient();
    const { data, error } = await client.auth.getSession();
    if (error) throw new Error('Could not read the authentication session.');

    let session = data.session;
    if (!session) {
      const { data: anonymousData, error: signInError } = await client.auth.signInAnonymously();
      if (signInError) {
        throw new Error('Could not start an anonymous session. Check Supabase Auth settings.');
      }
      session = anonymousData.session;
    }

    if (!session?.access_token) {
      throw new Error('Supabase Auth did not return an access token.');
    }
    return session.access_token;
  })();

  try {
    return await sessionPromise;
  } finally {
    sessionPromise = undefined;
  }
}
