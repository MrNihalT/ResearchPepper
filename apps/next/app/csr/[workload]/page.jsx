import { notFound } from 'next/navigation';
import Workload from '../../../components/Workload';
import { workloads } from '../../../lib/data';

export default async function Page({ params }) {
  const { workload } = await params;
  if (!workloads.includes(workload)) notFound();
  return <Workload mode="csr" workload={workload} />;
}
