import Hero from "@/components/Hero";
import FeatureGrid from "@/components/FeatureGrid";
import StatsBand from "@/components/StatsBand";
import HowItWorks from "@/components/HowItWorks";
import CTASection from "@/components/CTASection";

export default function HomePage() {
  return (
    <>
      <Hero />
      <FeatureGrid />
      <StatsBand />
      <HowItWorks />
      <CTASection />
    </>
  );
}
