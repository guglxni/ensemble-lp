import { ArrowRight, Plus, X } from 'lucide-react';
import { useLayoutEffect, useRef, useState } from 'react';
import { href } from '../router';
import { TechnologyMark, type Technology } from '../ui/TechnologyMark';

type TechnologyDetail = {
  mark: Technology;
  name: string;
  role: string;
  evidence: string;
  link: { label: string; href: string };
};

const guide = { label: 'Read the research guide', href: '/docs/RESEARCH-STUDIO.md' };
const observatory = { label: 'Explore testnet data', href: href.deployments() };

const groups: { title: string; entries: TechnologyDetail[] }[] = [
  {
    title: 'Testnet deployments and automation',
    entries: [
      {
        mark: 'uniswap',
        name: 'Uniswap v4',
        role: 'The EnsembleLP hook tracks time spent in each price bin through Uniswap v4’s afterSwap callback. The router uses the pooled forecast to size five concentrated-liquidity positions in the PoolManager.',
        evidence: 'Finalized swap, liquidity and scoring receipts are available across three testnets.',
        link: { label: 'See how the hook works', href: href.section('how') },
      },
      {
        mark: 'ethereum',
        name: 'Ethereum Sepolia',
        role: 'Ethereum Sepolia hosts an EnsembleLP hook, router and mock-token pool on its canonical Uniswap v4 PoolManager. The open-roster demo lets wallets commit and reveal forecasts on this lane.',
        evidence: 'The archived v1 run completed the full epoch lifecycle, from commitments through final scoring.',
        link: { label: 'View Ethereum Sepolia receipts', href: href.deployments('ethereum-sepolia') },
      },
      {
        mark: 'base',
        name: 'Base Sepolia',
        role: 'Base Sepolia runs a separate EnsembleLP pool on its Uniswap v4 deployment. The lane supports the same forecast and liquidity workflow with its own contracts and wallet demo.',
        evidence: 'The archived v1 receipts cover forecast commits, reveals, allocation, swaps and final scoring.',
        link: { label: 'View Base Sepolia receipts', href: href.deployments('base-sepolia') },
      },
      {
        mark: 'unichain',
        name: 'Unichain Sepolia',
        role: 'Unichain Sepolia runs EnsembleLP on its canonical Uniswap v4 PoolManager. It is also the destination for the archived Reactive callbacks that closed and finalized a v1 epoch.',
        evidence: 'Both callbacks have destination transaction receipts. The public wallet demo uses a separate hook and epoch.',
        link: { label: 'View Unichain Sepolia receipts', href: href.deployments('unichain-sepolia') },
      },
      {
        mark: 'reactive',
        name: 'Reactive Network',
        role: 'EnsembleLP uses a reactive contract on the Lasna testnet to listen for events and request epoch close and finalization through a callback adapter on the destination chain.',
        evidence: 'Ethereum Sepolia recorded both transitions in finalized epoch 5 receipts. An earlier Unichain Sepolia run also recorded both transitions.',
        link: { label: 'Inspect Reactive callbacks', href: href.deployments('reactive') },
      },
    ],
  },
  {
    title: 'Testnet data sources',
    entries: [
      {
        mark: 'ink',
        name: 'Ink',
        role: 'The observatory reads Ink Sepolia’s chain ID, finalized head and canonical test USDC transfers over the last 100 finalized blocks.',
        evidence: 'This measures token activity across the testnet. The transfer total excludes mints, burns and self-transfers.',
        link: observatory,
      },
      {
        mark: 'arbitrum',
        name: 'Arbitrum',
        role: 'The observatory reads finalized network state and test USDC activity from Arbitrum Sepolia. The project also targets it as the receiving chain for small treasury transfer trials.',
        evidence: 'The provider reads are available in the observatory. Treasury trial settlement awaits finalized destination evidence.',
        link: observatory,
      },
      {
        mark: 'chainlink',
        name: 'Chainlink',
        role: 'The observatory reads the Chainlink ETH/USD feed at a finalized Ethereum Sepolia block and checks the round data and timestamp before displaying the price.',
        evidence: 'The feed provides a research reference. Epoch scoring uses the mock pool’s own observed price-bin history.',
        link: observatory,
      },
      {
        mark: 'circle',
        name: 'Circle CCTP',
        role: 'EnsembleLP queries Circle’s standard CCTP fee schedule for test USDC from Unichain to Arbitrum. A separate treasury trial uses CCTP’s burn-and-mint path from Base Sepolia to Arbitrum Sepolia.',
        evidence: 'A fee read is available today. The treasury trial still needs a reconciled source burn, attestation and destination mint.',
        link: observatory,
      },
      {
        mark: 'across',
        name: 'Across',
        role: 'The observatory checks the Base Sepolia to Arbitrum Sepolia route catalogue. The treasury experiment can submit a capped test USDC deposit using a valid quote.',
        evidence: 'The integration can check route availability. A completed transfer requires a matching finalized destination fill, which is still unverified.',
        link: observatory,
      },
      {
        mark: 'flaunch',
        name: 'Flaunch',
        role: 'The observatory counts new launches from a pinned Base Sepolia Flaunch collection. An experimental receiver can forward attributed launch fees to a fixed research budget.',
        evidence: 'The launch counter reads finalized issuance events. The project still needs a verified fee claim and receiver receipt.',
        link: observatory,
      },
    ],
  },
  {
    title: 'Experimental contracts',
    entries: [
      {
        mark: 'brevis',
        name: 'Brevis',
        role: 'An experimental verifier is designed to accept a proof of an epoch result from a designated Brevis callback. It checks the circuit and task against the epoch before recording the result.',
        evidence: 'A compatible public testnet path and a verified EnsembleLP proof are still pending.',
        link: guide,
      },
      {
        mark: 'eigenlayer',
        name: 'EigenLayer',
        role: 'An experimental ballot snapshots a registered EigenLayer operator set. Operators independently replay an epoch and vote on its result, with agreement required from more than two thirds of the members.',
        evidence: 'The contract demonstrates an independent check on results. A public operator ballot is still pending.',
        link: guide,
      },
      {
        mark: 'fhenix',
        name: 'Fhenix',
        role: 'The CoFHE experiment lets a fixed group submit encrypted five-bin forecasts. After every participant submits and the deadline passes, the contract releases only the aggregate for decryption.',
        evidence: 'A public cohort and aggregate decryption are still pending. The wallet demo uses the existing commit-reveal flow.',
        link: guide,
      },
    ],
  },
];

export function TechnologyStack() {
  const [selected, setSelected] = useState<TechnologyDetail | null>(null);
  const dialog = useRef<HTMLDialogElement>(null);
  const trigger = useRef<HTMLButtonElement>(null);
  const closeButton = useRef<HTMLButtonElement>(null);
  const evidenceLink = useRef<HTMLAnchorElement>(null);
  const nativeModal = typeof HTMLDialogElement !== 'undefined' && typeof HTMLDialogElement.prototype.showModal === 'function';

  useLayoutEffect(() => {
    if (selected) {
      if (nativeModal && dialog.current && !dialog.current.open) dialog.current.showModal();
      closeButton.current?.focus({ preventScroll: true });
    } else {
      trigger.current?.focus({ preventScroll: true });
    }
  }, [nativeModal, selected]);

  function dismiss() {
    if (nativeModal) dialog.current?.close();
    else setSelected(null);
  }

  return (
    <section className="section technology-stack" aria-labelledby="technology-heading">
      <header className="section-head">
        <h2 id="technology-heading">Networks and protocols</h2>
      </header>
      {groups.map(({ title, entries }) => (
        <section className="technology-group" aria-label={title} key={title}>
          <h3>{title}</h3>
          <ul>
            {entries.map((entry) => (
              <li key={entry.mark}>
                <button
                  type="button"
                  className="technology-card"
                  data-mark={entry.mark}
                  aria-haspopup="dialog"
                  onClick={(event) => {
                    trigger.current = event.currentTarget;
                    setSelected(entry);
                  }}
                >
                  <TechnologyMark technology={entry.mark} />
                  <span>{entry.name}</span>
                  <Plus className="technology-card-affordance" size={14} aria-hidden="true" />
                </button>
              </li>
            ))}
          </ul>
        </section>
      ))}
      {!nativeModal && selected && <div className="technology-dialog-overlay" aria-hidden="true" onClick={dismiss} />}
      <dialog
        ref={dialog}
        className={nativeModal ? 'technology-dialog' : 'technology-dialog technology-dialog-fallback'}
        open={nativeModal ? undefined : selected !== null}
        aria-modal="true"
        aria-labelledby="technology-dialog-title"
        aria-describedby="technology-dialog-role"
        onClose={() => setSelected(null)}
        onKeyDown={(event) => {
          if (nativeModal) return;
          if (event.key === 'Escape') {
            event.preventDefault();
            dismiss();
          }
          const last = event.shiftKey ? closeButton.current : evidenceLink.current;
          if (event.key === 'Tab' && event.target === last) {
            event.preventDefault();
            (event.shiftKey ? evidenceLink.current : closeButton.current)?.focus();
          }
        }}
        onClick={(event) => {
          if (event.target !== event.currentTarget) return;
          const bounds = event.currentTarget.getBoundingClientRect();
          if (event.clientX < bounds.left || event.clientX > bounds.right ||
              event.clientY < bounds.top || event.clientY > bounds.bottom) {
            event.currentTarget.close();
          }
        }}
      >
        {selected && (
          <div className="technology-dialog-content" data-mark={selected.mark}>
            <header>
              <TechnologyMark technology={selected.mark} />
              <button
                ref={closeButton}
                type="button"
                className="technology-dialog-close"
                aria-label="Close technology details"
                onClick={dismiss}
              >
                <X size={20} aria-hidden="true" />
              </button>
            </header>
            <h3 id="technology-dialog-title">{selected.name}</h3>
            <p id="technology-dialog-role">{selected.role}</p>
            <p className="technology-dialog-evidence">{selected.evidence}</p>
            <a ref={evidenceLink} className="button-link" href={selected.link.href} onClick={dismiss}>
              {selected.link.label} <ArrowRight size={15} aria-hidden="true" />
            </a>
          </div>
        )}
      </dialog>
    </section>
  );
}
