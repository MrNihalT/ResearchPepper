import { notFound } from 'next/navigation';
import Workload from '../../../components/Workload';
import { loadWorkload, workloads } from '../../../lib/data';

export const dynamic = 'force-dynamic';

export default async function Page({ params }) {
  const { workload } = await params;
  if (!workloads.includes(workload)) notFound();
  const data = await loadWorkload(workload, 'ssr');
  return <Workload mode="ssr" workload={workload} initialData={data} />;
}
