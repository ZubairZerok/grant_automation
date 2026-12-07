import { Suspense } from "react";
import type { Metadata } from "next";
import AgroTechLab from "./AgroTechLab";
import { IdeaGridSkeleton } from "./shared";

export const metadata: Metadata = {
  title: "AgroTech Lab — Robotics, AgroMecha & Smart-Farm Ventures | ScholarInsyt",
  description:
    "Research-backed AgroTech, AgroMecha and agricultural robotics business ideas from Bangladesh, scored on feasibility, impact and evidence.",
};

// The lab keeps its filters in the URL (useSearchParams), so it must render
// inside a Suspense boundary to keep the route prerenderable.
export default function AgroTechPage() {
  return (
    <Suspense fallback={<IdeaGridSkeleton n={9} />}>
      <AgroTechLab />
    </Suspense>
  );
}
