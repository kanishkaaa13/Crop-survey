import dynamic from "next/dynamic";

const ViewerPageClient = dynamic(() => import("@/components/viewer/ViewerPageClient"), {
  ssr: false,
  loading: () => <div className="min-h-screen bg-slate-950" />,
});

interface ViewerPageProps {
  params: {
    analysisId: string;
  };
}

export default function ViewerPage({ params }: ViewerPageProps) {
  return <ViewerPageClient analysisId={params.analysisId} />;
}
