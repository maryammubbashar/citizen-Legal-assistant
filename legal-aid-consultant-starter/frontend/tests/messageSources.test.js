import assert from 'node:assert/strict';
import test from 'node:test';
import { getCitationSelection, getSourcesMessage } from '../src/utils/messageSources.js';

test('citation selection points to the message and source that were clicked', () => {
  const earlier = {
    id: 'assistant-1',
    role: 'assistant',
    sources: [{ id: 1, title: 'Earlier source' }],
  };
  const later = {
    id: 'assistant-2',
    role: 'assistant',
    sources: [{ id: 1, title: 'Latest source' }],
  };

  const selection = getCitationSelection(earlier, 1);
  const activeMessage = getSourcesMessage([earlier, later], selection.messageId);

  assert.deepEqual(selection, { messageId: 'assistant-1', sourceId: '1' });
  assert.equal(activeMessage.sources[0].title, 'Earlier source');
});

test('the latest assistant message is selected when no citation was clicked', () => {
  const messages = [
    { id: 'assistant-1', role: 'assistant', sources: [{ id: 1 }] },
    { id: 'user-2', role: 'user', sources: [] },
    { id: 'assistant-2', role: 'assistant', sources: [{ id: 2 }] },
  ];

  assert.equal(getSourcesMessage(messages, null).id, 'assistant-2');
});
