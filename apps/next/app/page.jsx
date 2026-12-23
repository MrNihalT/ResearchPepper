export default function Home() {
  return <main><h1>Rendering research fixture</h1><p>Choose a rendering mode and workload.</p><nav>{['csr', 'ssr', 'ssg', 'isr'].map(mode => <p key={mode}><a href={`/${mode}/content`}>{mode.toUpperCase()}</a></p>)}</nav></main>;
}
