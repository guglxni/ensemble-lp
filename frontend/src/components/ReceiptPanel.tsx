import { useState } from 'react';
import type { ForecastPreviewResponse } from '../types/api';

type Feedback = { tone: 'ok' | 'fail'; message: string } | null;

export function ReceiptPanel({ response }: { response: ForecastPreviewResponse }) {
  const [feedback, setFeedback] = useState<Feedback>(null);
  const digest = response.evidence.preview_digest;
  const copy = async () => {
    try {
      if (!navigator.clipboard) throw new Error('unavailable');
      await navigator.clipboard.writeText(digest);
      setFeedback({ tone: 'ok', message: 'Preview digest copied.' });
    } catch {
      setFeedback({ tone: 'fail', message: 'Clipboard access was denied; select the digest text to copy it manually.' });
    }
  };
  const download = () => {
    try {
      const blob = new Blob([`${JSON.stringify(response, null, 2)}\n`], { type: 'application/json' });
      const url = URL.createObjectURL(blob);
      const link = document.createElement('a');
      link.href = url;
      link.download = `ensemblelp-synthetic-receipt-${digest.slice(0, 12)}.json`;
      link.click();
      URL.revokeObjectURL(url);
      setFeedback({ tone: 'ok', message: 'Synthetic receipt downloaded (the exact last server response).' });
    } catch {
      setFeedback({ tone: 'fail', message: 'The browser blocked the download.' });
    }
  };
  return <details className="panel receipt-panel">
    <summary>Inspect exact synthetic response</summary>
    <p>Server digest is preserved exactly. It is not a chain commitment.</p>
    <div className="digest-bar">
      <span className="digest-label">{response.evidence.digest_algorithm} preview digest · not_chain_commitment: {String(response.evidence.not_chain_commitment)}</span>
      <code className="digest">{digest}</code>
      <div className="editor-actions">
        <button className="button button-secondary" type="button" onClick={() => { void copy(); }}>Copy digest</button>
        <button className="button button-quiet" type="button" onClick={download}>Download synthetic receipt</button>
      </div>
      <p className={`receipt-feedback ${feedback?.tone === 'fail' ? 'is-fail' : ''}`} aria-live="polite">{feedback?.message ?? ''}</p>
    </div>
    <pre tabIndex={0} aria-label="Exact synthetic response JSON">{JSON.stringify(response, null, 2)}</pre>
  </details>;
}
