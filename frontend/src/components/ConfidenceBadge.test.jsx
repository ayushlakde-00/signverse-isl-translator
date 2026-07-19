import { describe, it, expect } from 'vitest';
import { render, screen } from '@testing-library/react';
import ConfidenceBadge from './ConfidenceBadge';

describe('ConfidenceBadge', () => {
  it('renders the percentage rounded from the score', () => {
    render(<ConfidenceBadge score={0.876} source="rule_based" />);
    expect(screen.getByText(/88% confidence/)).toBeInTheDocument();
  });

  it('shows a human-readable label for the gloss source', () => {
    render(<ConfidenceBadge score={0.9} source="llm_assisted" />);
    expect(screen.getByText(/AI-assisted/)).toBeInTheDocument();
  });

  it('shows the hybrid label correctly', () => {
    render(<ConfidenceBadge score={0.95} source="hybrid" />);
    expect(screen.getByText(/Hybrid/)).toBeInTheDocument();
  });

  it('handles a missing score gracefully', () => {
    render(<ConfidenceBadge score={undefined} source="rule_based" />);
    expect(screen.getByText(/0% confidence/)).toBeInTheDocument();
  });
});
