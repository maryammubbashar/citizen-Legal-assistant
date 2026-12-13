import { getAccessToken } from './supabase';

const API_BASE_URL = (import.meta.env.VITE_API_BASE_URL || 'http://127.0.0.1:8000/api/v1').replace(
  /\/+$/,
  '',
);

export class ApiError extends Error {
  constructor(message, { status = 0, code = 'request_failed' } = {}) {
    super(message);
    this.name = 'ApiError';
    this.status = status;
    this.code = code;
  }
}

async function readError(response) {
  const contentType = response.headers.get('content-type') || '';
  if (contentType.includes('application/json')) {
    const body = await response.json();
    const error = body?.error || body;
    return new ApiError(error?.message || `Request failed (${response.status}).`, {
      status: response.status,
      code: error?.code || 'request_failed',
    });
  }
  return new ApiError(`Request failed (${response.status}).`, {
    status: response.status,
  });
}

async function request(path, options = {}) {
  const { auth = true, headers: suppliedHeaders, ...fetchOptions } = options;
  const headers = new Headers(suppliedHeaders || {});

  if (fetchOptions.body !== undefined && !(fetchOptions.body instanceof FormData)) {
    headers.set('Content-Type', 'application/json');
  }
  if (auth) {
    headers.set('Authorization', `Bearer ${await getAccessToken()}`);
  }

  const response = await fetch(`${API_BASE_URL}${path}`, {
    ...fetchOptions,
    headers,
  });

  if (!response.ok) throw await readError(response);
  if (response.status === 204) return null;
  return response.json();
}

function queryString(params) {
  const search = new URLSearchParams();
  for (const [key, value] of Object.entries(params)) {
    if (value !== undefined && value !== null && value !== '') {
      search.set(key, String(value));
    }
  }
  const query = search.toString();
  return query ? `?${query}` : '';
}

export const getBackendHealth = () => request('/health', { auth: false });
export const getDatabaseStatus = () => request('/health/db', { auth: false });
export const getLanguages = () => request('/languages', { auth: false });
export const getLegalCategories = (language = 'en') =>
  request(`/legal-categories${queryString({ language })}`, { auth: false });

export const getConversations = (params = {}) => request(`/conversations${queryString(params)}`);

export const createConversation = (payload) =>
  request('/conversations', {
    method: 'POST',
    body: JSON.stringify(payload),
  });

export const getConversationMessages = (conversationId, params = {}) =>
  request(`/conversations/${encodeURIComponent(conversationId)}/messages${queryString(params)}`);

export const overrideConversationCategory = (conversationId, categorySlug) =>
  request(`/conversations/${encodeURIComponent(conversationId)}/category`, {
    method: 'PATCH',
    body: JSON.stringify({ category_slug: categorySlug }),
  });

export const sendFeedback = (payload) =>
  request('/feedback', {
    method: 'POST',
    body: JSON.stringify(payload),
  });

export async function streamChat(payload, onEvent, { signal } = {}) {
  const response = await fetch(`${API_BASE_URL}/chat`, {
    method: 'POST',
    headers: {
      Authorization: `Bearer ${await getAccessToken()}`,
      'Content-Type': 'application/json',
      Accept: 'text/event-stream',
    },
    body: JSON.stringify(payload),
    signal,
  });

  if (!response.ok) throw await readError(response);
  if (!response.body) {
    throw new ApiError('The server did not start a response stream.');
  }

  const reader = response.body.getReader();
  const decoder = new TextDecoder();
  let buffer = '';

  function dispatch(frame) {
    let event = 'message';
    const data = [];
    for (const line of frame.split('\n')) {
      if (line.startsWith('event:')) event = line.slice(6).trim();
      if (line.startsWith('data:')) data.push(line.slice(5).trimStart());
    }
    if (!data.length) return;

    let parsed;
    try {
      parsed = JSON.parse(data.join('\n'));
    } catch (error) {
      if (error instanceof SyntaxError) {
        throw new ApiError('The server sent an invalid stream event.');
      }
      throw error;
    }
    if (event === 'meta' || event === 'done') {
      parsed.sources = Array.isArray(parsed.sources) ? parsed.sources : [];
    }
    onEvent({ event, data: parsed });
  }

  try {
    while (true) {
      const { done, value } = await reader.read();
      buffer += decoder.decode(value, { stream: !done });
      buffer = buffer.replace(/\r\n/g, '\n');
      if (done) buffer = buffer.replace(/\r/g, '\n');
      let boundary = buffer.indexOf('\n\n');
      while (boundary !== -1) {
        dispatch(buffer.slice(0, boundary));
        buffer = buffer.slice(boundary + 2);
        boundary = buffer.indexOf('\n\n');
      }
      if (done) break;
    }
    if (buffer.trim()) dispatch(buffer);
  } finally {
    reader.releaseLock();
  }
}
