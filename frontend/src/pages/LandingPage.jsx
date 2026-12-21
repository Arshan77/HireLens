import { Link } from 'react-router-dom';
import Navbar from '../components/layout/Navbar';
import Footer from '../components/layout/Footer';

const TICKER = [
  'Skill coverage',
  'Text similarity',
  'Experience',
  'Resume structure',
  'Role fit',
  'Skill gaps',
];

const LEDGER = [
  {
    weight: '40',
    unit: 'Skill coverage',
    title: 'Which required skills you actually list',
    body: 'Every skill in the job description is matched against yours, aliases and all. Required skills count more than preferred ones.',
    notes: ['required vs preferred split', 'alias-aware matching', 'same taxonomy as role fit'],
  },
  {
    weight: '30',
    unit: 'Text similarity',
    title: 'How close the wording runs',
    body: 'A term-frequency cosine comparison of your resume against the posting, so vocabulary gaps show up before a recruiter finds them.',
    notes: ['stop words removed', 'technical terms preserved', '0-100 scale'],
  },
  {
    weight: '15',
    unit: 'Experience',
    title: 'Years and degree against the ask',
    body: 'Required years are read from the posting; your tenure is calculated from dated roles only, never from education ranges.',
    notes: ['dated work ranges', 'overlaps merged', 'degree level compared'],
  },
  {
    weight: '15',
    unit: 'Resume structure',
    title: 'Whether a parser can read it',
    body: 'Section completeness, action verbs, and quantified results. Nothing subjective, nothing invented.',
    notes: ['six standard sections', 'action verb usage', 'metrics count'],
  },
];

const STEPS = [
  {
    n: '1.',
    title: 'Upload',
    body: 'Drop in a PDF or DOCX up to 5 MB. Text and sections are parsed on the server, then stored with your account.',
  },
  {
    n: '2.',
    title: 'Paste the posting',
    body: 'Add the full job description and an optional title. Required and preferred qualifications are separated automatically.',
  },
  {
    n: '3.',
    title: 'Read the report',
    body: 'A per-criterion score, the skills you are missing, role fit, and a short ordered list of what to fix first.',
  },
];

function MockReport() {
  const bars = [
    { label: 'Skill coverage', value: 82 },
    { label: 'Text similarity', value: 64 },
    { label: 'Experience', value: 100 },
    { label: 'Resume structure', value: 88 },
  ];

  return (
    <div className="mock-wrap" style={{ padding: '10px 0' }}>
      <div className="mock">
        <div className="big">
          <b>74</b>
          <span>overall match</span>
        </div>
        <div className="bars">
          {bars.map((bar) => (
            <div className="bar-row" key={bar.label}>
              <span className="lbl">{bar.label}</span>
              <span className="num">{bar.value}%</span>
              <span className="trk">
                <span className="fill" style={{ width: `${bar.value}%` }} />
              </span>
            </div>
          ))}
        </div>
        <div style={{ display: 'flex', flexDirection: 'column', gap: 10 }}>
          <div>
            <p style={{ fontSize: 11, fontWeight: 600, color: 'var(--ink-3)', marginBottom: 6 }}>Matched</p>
            <div className="chips">
              <span className="chip chip-good">Python</span>
              <span className="chip chip-good">PostgreSQL</span>
              <span className="chip chip-good">Docker</span>
            </div>
          </div>
          <div>
            <p style={{ fontSize: 11, fontWeight: 600, color: 'var(--ink-3)', marginBottom: 6 }}>To add</p>
            <div className="chips">
              <span className="chip chip-bad">Kubernetes</span>
              <span className="chip chip-warn">Redis</span>
            </div>
          </div>
        </div>
      </div>
    </div>
  );
}

export default function LandingPage() {
  return (
    <div>
      <Navbar />

      <main className="wrap">
        <section className="hero">
          <div className="hero-top">
            <span className="eyebrow">
              <i aria-hidden="true" />
              Explainable by design
            </span>
            <h1>
              Read your resume the way a recruiter <em>actually</em> will.
            </h1>
          </div>

          <div className="hero-sub">
            <p>
              Paste a job description and see where you stand: which required skills you cover, what your wording
              misses, and what to fix first. Every number shows its work.
            </p>
            <div className="cta">
              <Link to="/register" className="btn btn-primary">
                Analyze a resume
              </Link>
              <a href="#how-it-works" className="btn btn-ghost">
                See how it works
              </a>
            </div>
          </div>

          <MockReport />

          <div className="ticker" aria-hidden="true">
            <div className="ticker-track">
              {[...TICKER, ...TICKER].map((item, i) => (
                <span key={`${item}-${i}`}>{item}</span>
              ))}
            </div>
          </div>
        </section>

        <section id="scoring" className="sec">
          <div className="sec-head">
            <h2>
              Four criteria. One score. <em>No black box.</em>
            </h2>
            <p>
              The same weighted formula every time, applied to the posting you paste. Nothing is generated by a model.
            </p>
          </div>

          <div className="ledger">
            {LEDGER.map((row, index) => (
              <div className={`lrow${index === 0 ? ' lrow-lead' : ''}`} key={row.unit}>
                <div className="lw">
                  {row.weight}%
                  <small>{row.unit}</small>
                </div>
                <div className="lname">
                  <h3>{row.title}</h3>
                  <p>{row.body}</p>
                </div>
                <div className="lspec">
                  {row.notes.map((note) => (
                    <span key={note}>
                      <b>{note}</b>
                    </span>
                  ))}
                </div>
              </div>
            ))}
          </div>
        </section>

        <section id="how-it-works" className="sec">
          <div className="sec-head">
            <h2>
              Three steps, about <em>thirty seconds.</em>
            </h2>
            <p>You keep every report in your history, so you can compare versions of your resume.</p>
          </div>

          <div className="steps">
            {STEPS.map((step) => (
              <div className="stp" key={step.title}>
                <span className="n">{step.n}</span>
                <h3>{step.title}</h3>
                <p>{step.body}</p>
              </div>
            ))}
          </div>
        </section>

        <section id="transparency" className="sec" style={{ paddingBottom: 0 }}>
          <div className="band">
            <div>
              <h2>
                Know the gap before <em>you apply.</em>
              </h2>
              <p>
                Free to start. Your resumes and reports stay tied to your account, and you can delete either at any
                time.
              </p>
            </div>
            <Link to="/register" className="btn">
              Create an account
            </Link>
          </div>
        </section>
      </main>

      <Footer />
    </div>
  );
}