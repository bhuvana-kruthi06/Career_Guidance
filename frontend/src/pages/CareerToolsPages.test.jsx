import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';
import { ApplicationsPage, InterviewCoachPage } from './CareerToolsPages.jsx';

const { accountMock } = vi.hoisted(() => ({ accountMock: vi.fn() }));
vi.mock('../auth/AuthContext.jsx', () => ({ useAuth: () => ({ enabled: true, accessToken: 'test-token', loading: false }) }));
vi.mock('../api/auth.js', () => ({ authApi: { account: accountMock } }));

class MockSpeechRecognition {
  static latest;
  constructor() { MockSpeechRecognition.latest = this; }
  start() {}
  stop() { this.onend?.(); }
}

describe('interview answer submission', () => {
  beforeEach(() => {
    accountMock.mockReset();
    accountMock.mockImplementation((path, _token, options = {}) => {
      if (path === '/interviews' && options.method === 'POST') return Promise.resolve({
        sessionId: 'session-1', role: 'Analyst', type: 'Behavioral', difficulty: 'Beginner', status: 'In Progress',
        questions: [{ id: 'question-1', prompt: 'Tell me about a project.' }], answers: [],
      });
      if (path.endsWith('/answers')) return Promise.resolve({ feedback: { score: 80 }, currentQuestion: 1 });
      return Promise.resolve([]);
    });
    Object.defineProperty(globalThis, 'webkitSpeechRecognition', { configurable: true, value: MockSpeechRecognition });
    Object.defineProperty(navigator, 'mediaDevices', { configurable: true, value: { getUserMedia: vi.fn().mockResolvedValue({ getTracks: () => [{ stop: vi.fn() }] }) } });
  });
  afterEach(() => { cleanup(); delete globalThis.webkitSpeechRecognition; delete navigator.mediaDevices; });

  async function openSession() {
    render(<InterviewCoachPage />);
    fireEvent.click(screen.getByRole('button', { name: 'Start interview' }));
    await screen.findByRole('heading', { name: 'Tell me about a project.' });
  }

  it('enables only for non-whitespace typed answers and updates when edited or cleared', async () => {
    await openSession();
    const submit = screen.getByRole('button', { name: 'Submit answer' });
    const input = screen.getByPlaceholderText('Tap Answer by voice or type your answer…');
    expect(submit.disabled).toBe(true);
    fireEvent.change(input, { target: { value: '   ' } });
    expect(submit.disabled).toBe(true);
    fireEvent.change(input, { target: { value: 'I planned and delivered a project.' } });
    expect(submit.disabled).toBe(false);
    fireEvent.change(input, { target: { value: '' } });
    expect(submit.disabled).toBe(true);
  });

  it('uses the recognized voice transcript as the same validated and submitted answer', async () => {
    await openSession();
    fireEvent.click(screen.getByRole('button', { name: /Answer by voice/ }));
    await waitFor(() => expect(MockSpeechRecognition.latest).toBeTruthy());
    MockSpeechRecognition.latest.onresult({ results: [{ 0: { transcript: 'I led a project team.' } }] });
    const submit = screen.getByRole('button', { name: 'Submit answer' });
    await waitFor(() => expect(submit.disabled).toBe(false));
    fireEvent.click(submit);
    await waitFor(() => expect(accountMock.mock.calls.filter(([path]) => path.endsWith('/answers'))).toHaveLength(1));
    expect(accountMock.mock.calls.find(([path]) => path.endsWith('/answers'))[2].body.answer).toBe('I led a project team.');
  });
});

describe('job fit inside the application tracker', () => {
  beforeEach(() => {
    accountMock.mockReset();
    accountMock.mockImplementation((path, _token, options = {}) => {
      if (path === '/applications/summary') return Promise.resolve({ active: 0, interviewsScheduled: 0, offers: 0, followUpsDue: 0 });
      if (path.startsWith('/applications')) return Promise.resolve([]);
      if (path === '/job-descriptions' && options.method === 'POST') return Promise.resolve({ analysisId: 12, jobTitle: 'Junior Analyst', company: 'Example Co', matchPercent: 76, matchedSkills: ['SQL'], missingSkills: [], missingKeywords: [], resumeSuggestions: [], recommendedLearningTasks: [], method: 'LOCAL_PROFILE_MATCH' });
      if (path === '/job-descriptions') return Promise.resolve([{ analysisId: 7, jobTitle: 'Saved Analyst Role', company: 'Earlier Co', matchPercent: 61 }]);
      return Promise.resolve({});
    });
  });

  it('keeps job description comparison and saved history available within Applications', async () => {
    render(<ApplicationsPage setPage={vi.fn()} />);
    fireEvent.click(await screen.findByText('Analyze a job description'));
    expect(await screen.findByText('Saved Analyst Role')).toBeTruthy();

    fireEvent.change(screen.getByPlaceholderText('Paste responsibilities, qualifications, and required skills…'), {
      target: { value: 'We need a junior analyst with SQL, reporting, communication, and data validation experience.' },
    });
    fireEvent.click(screen.getByRole('button', { name: 'Analyze job fit' }));

    expect(await screen.findByText('76%')).toBeTruthy();
    expect(accountMock).toHaveBeenCalledWith('/job-descriptions', 'test-token', expect.objectContaining({ method: 'POST' }));
  });
});
