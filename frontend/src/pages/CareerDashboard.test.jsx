import { afterEach, describe, expect, it, vi } from 'vitest';
import { cleanup, render, screen } from '@testing-library/react';

const { account } = vi.hoisted(() => ({ account: vi.fn() }));

vi.mock('../auth/AuthContext.jsx', () => ({ useAuth: () => ({ enabled: true, accessToken: 'dashboard-test-token' }) }));
vi.mock('../api/auth.js', () => ({ authApi: { account } }));

import CareerDashboard from './CareerDashboard.jsx';

afterEach(() => { cleanup(); vi.clearAllMocks(); });

describe('dashboard roadmap summary', () => {
  it('uses the canonical multi-phase roadmap completion values', async () => {
    account.mockImplementation(async (path) => {
      if (path === '/resumes') return [];
      if (path === '/skill-gaps') return { targetRole: { code: '15-1252.00' }, completionPercent: 25, skills: [] };
      if (path === '/applications/summary') return { active: 0, interviewsScheduled: 0, followUpsDue: 0 };
      if (path === '/interviews') return [];
      if (path === '/projects') return { projects: [] };
      if (path === '/roadmap') return {
        generated: true, completionPercent: 50, completedItems: 3, totalItems: 6,
        phases: [{ weeks: [{ tasks: [{ id: 'next-task', title: 'Practise SQL', complete: false }] }] }],
      };
      if (path === '/applications') return [];
      throw new Error(`Unexpected account API request: ${path}`);
    });

    render(<CareerDashboard firstName="Sam" profile={{ completeness: 75 }} ratings={{}} interests={[]}
      results={[]} savedCount={0} completedSteps={0} totalSteps={0} setPage={vi.fn()} onAskMentor={vi.fn()} />);

    expect(await screen.findByText('50%')).toBeTruthy();
    expect(screen.getByText('3/6')).toBeTruthy();
    expect(screen.getByText('Practise SQL')).toBeTruthy();
  });
});
