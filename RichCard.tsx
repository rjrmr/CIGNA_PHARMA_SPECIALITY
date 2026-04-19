import BenefitComparisonCard from './cards/BenefitComparisonCard';
import CostBreakdownCard from './cards/CostBreakdownCard';
import RecommendationCard from './cards/RecommendationCard';
import PharmacyCard from './cards/PharmacyCard';
import MedicationCard from './cards/MedicationCard';
import MemberProfileCard from './cards/MemberProfileCard';
import StepTherapyCard from './cards/StepTherapyCard';
import AdherenceGauge from './cards/AdherenceGauge';
import BenefitPathwayCard from './cards/BenefitPathwayCard';

interface RichCardProps {
  type: string;
  payload: Record<string, unknown>;
}

export default function RichCard({ type, payload }: RichCardProps) {
  switch (type) {
    case 'benefit_comparison':
      return <BenefitComparisonCard data={payload} />;
    case 'cost_breakdown':
      return <CostBreakdownCard data={payload} />;
    case 'recommendation':
      return <RecommendationCard data={payload} />;
    case 'pharmacy_map':
      return <PharmacyCard data={payload} />;
    case 'medication_info':
      return <MedicationCard data={payload} />;
    case 'member_profile':
      return <MemberProfileCard data={payload} />;
    case 'step_therapy':
      return <StepTherapyCard data={payload} />;
    case 'adherence_gauge':
      return <AdherenceGauge data={payload} />;
    case 'benefit_pathway':
      return <BenefitPathwayCard data={payload} />;
    case 'specialty_routing':
      return <PharmacyCard data={payload} />;
    default:
      return (
        <div className="glass-card p-3 text-xs text-gray-500">
          Unknown card: {type}
        </div>
      );
  }
}
