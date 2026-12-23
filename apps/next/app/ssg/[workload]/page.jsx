import { notFound } from 'next/navigation';
import Workload from '../../../components/Workload';
import { loadWorkload, workloads } from '../../../lib/data';

export const dynamic = 'force-static';
export const revalidate = false;
export function generateStaticParams() { return workloads.map(workload => ({ workload })); }

export default async function Page({ params }) {
  const { workload } = await params;
  if (!workloads.includes(workload)) notFound();
  const data = await loadWorkload(workload, 'ssg');
  return <Workload mode="ssg" workload={workload} initialData={data} />;
}
