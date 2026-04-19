import { User, Pill, MapPin, Truck, Heart } from 'lucide-react';

interface MemberProfileCardProps {
  data: Record<string, unknown>;
}

export default function MemberProfileCard({ data }: MemberProfileCardProps) {
  const name = (data.name ?? 'Member') as string;
  const memberId = (data.member_id ?? '') as string;
  const planId = (data.plan_id ?? '') as string;
  const medications = (data.medications ?? []) as string[];
  const preferences = (data.pharmacy_preferences ?? {}) as Record<string, boolean | string>;
  const location = (data.location ?? {}) as Record<string, string>;
  const dob = (data.date_of_birth ?? '') as string;

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-3">
        <div className="w-10 h-10 rounded-full bg-gradient-to-br from-blue-500/30 to-purple-500/30 border border-blue-500/30 flex items-center justify-center">
          <User className="w-5 h-5 text-blue-400" />
        </div>
        <div>
          <h3 className="text-sm font-semibold text-gray-200">{name}</h3>
          <p className="text-[10px] text-gray-500">
            {memberId} · Plan: {planId}
            {dob && ` · DOB: ${dob}`}
          </p>
        </div>
      </div>

      {/* Medications */}
      {medications.length > 0 && (
        <div>
          <p className="text-[10px] text-gray-500 mb-1.5 flex items-center gap-1">
            <Pill className="w-3 h-3" /> Current Medications
          </p>
          <div className="flex flex-wrap gap-1.5">
            {medications.map((med) => (
              <span
                key={med}
                className="text-[10px] px-2 py-0.5 rounded-full bg-pink-500/10 text-pink-300 border border-pink-500/20"
              >
                {med}
              </span>
            ))}
          </div>
        </div>
      )}

      {/* Preferences */}
      <div className="flex flex-wrap gap-2 text-[10px] text-gray-500">
        {preferences.mail_order_enrolled && (
          <span className="flex items-center gap-1 px-2 py-0.5 rounded bg-green-500/10 text-green-400 border border-green-500/20">
            <Truck className="w-2.5 h-2.5" /> Mail-Order
          </span>
        )}
        {preferences.prefers_90_day && (
          <span className="flex items-center gap-1 px-2 py-0.5 rounded bg-blue-500/10 text-blue-400 border border-blue-500/20">
            <Heart className="w-2.5 h-2.5" /> 90-Day Supply
          </span>
        )}
        {location.zip_code && (
          <span className="flex items-center gap-1 px-2 py-0.5 rounded bg-white/5 text-gray-400 border border-white/10">
            <MapPin className="w-2.5 h-2.5" /> {location.zip_code as string}
          </span>
        )}
      </div>
    </div>
  );
}
