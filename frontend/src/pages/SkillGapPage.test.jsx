import { afterEach, beforeEach, describe, expect, it, vi } from 'vitest';
import { cleanup, fireEvent, render, screen, waitFor } from '@testing-library/react';

const { account } = vi.hoisted(() => ({ account: vi.fn() }));
vi.mock('../auth/AuthContext.jsx', () => ({ useAuth: () => ({ enabled: true, accessToken: 'skill-test-token', loading: false }) }));
vi.mock('../api/auth.js', () => ({ authApi: { account } }));

import SkillGapPage from './SkillGapPage.jsx';

afterEach(() => { cleanup(); vi.clearAllMocks(); });
beforeEach(() => {
  account.mockReset();
  account.mockImplementation((path, _token, options = {}) => {
    if (path === '/skill-gaps/evidence' && options.method === 'POST') return Promise.resolve(report([{ id: 4, evidenceType: 'Project', title: options.body.title, url: '', notes: '' }]));
    if (path.startsWith('/skill-gaps/evidence/') && options.method === 'DELETE') return Promise.resolve(report([]));
    return Promise.resolve(report([]));
  });
});

function report(evidence) {
  return { targetRole: { code: '15-1252.00', title: 'Software Developer' }, learned: 0, learning: 0, total: 1, completionPercent: 0,
    skills: [{ name: 'Programming', category: 'Backend', currentLevel: 3, requiredLevel: 5, gap: 2, importance: 4, priority: 'Important', status: 'Not started', resources: [], resumeMentioned: false, evidence }] };
}

describe('skill evidence passport', () => {
  it('saves evidence against the selected role skill and renders it from the updated report', async () => {
    render(<SkillGapPage />);
    fireEvent.click(await screen.findByRole('button', { name: /add evidence/i }));
    fireEvent.change(screen.getByLabelText('Title'), { target: { value: 'Portfolio API project' } });
    fireEvent.click(screen.getByRole('button', { name: 'Save evidence' }));

    expect(await screen.findByText('Portfolio API project')).toBeTruthy();
    expect(screen.getByRole('status').textContent).toMatch(/evidence saved/i);
    expect(account).toHaveBeenCalledWith('/skill-gaps/evidence', 'skill-test-token', expect.objectContaining({
      method: 'POST', body: expect.objectContaining({ skillName: 'Programming', evidenceType: 'Project', title: 'Portfolio API project' }),
    }));
  });
});
