import './styles.css';

export const metadata = {
  title: 'Rendering Research Fixture',
  description: 'Synthetic matched workloads for a rendering study'
};

export default function Layout({ children }) {
  return <html lang="en"><body>{children}</body></html>;
}
