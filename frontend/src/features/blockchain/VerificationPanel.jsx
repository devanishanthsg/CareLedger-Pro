import { Button } from '../../components/ui/Controls'

const evidence = ['Artifact hash (SHA-256)', 'Application audit Merkle root', 'Inclusion proof', 'Finalized commitment']

export default function VerificationPanel() {
  return <>
    <h2>Audit verification</h2>
    <div className="proof-grid">
      <dl>
        {evidence.map(label => <div key={label}><dt>{label}</dt><dd>Unavailable</dd></div>)}
        <div><dt>Verification result</dt><dd>Not performed</dd></div>
      </dl>
      <section>
        <h3>What a check could establish</h3>
        <p>Matching an artifact’s SHA-256 digest against an authenticated expected digest checks file consistency.</p>
        <p>The application’s training audit Merkle root is separate from CometBFT’s block and transaction commitments.</p>
        <p>An inclusion proof can link one entry to a trusted root. It cannot establish correct training, clinical accuracy or a complete round.</p>
      </section>
    </div>
    <Button disabled aria-describedby="proof-note">Verify inclusion</Button>
    <p id="proof-note">Requires an approved verifier, proof data and a trusted finalized commitment.</p>
  </>
}
