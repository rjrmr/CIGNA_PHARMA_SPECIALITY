import { MapPin, Phone, Clock, Truck, Store, Star } from 'lucide-react';

interface PharmacyCardProps {
  data: Record<string, unknown>;
}

export default function PharmacyCard({ data }: PharmacyCardProps) {
  const pharmacies = (data.pharmacies ?? (data.name ? [data] : [])) as Record<string, unknown>[];

  return (
    <div className="glass-card p-4 space-y-3">
      <div className="flex items-center gap-2">
        <MapPin className="w-4 h-4 text-cyan-400" />
        <h3 className="text-sm font-semibold text-gray-200">Nearby Pharmacies</h3>
      </div>

      <div className="space-y-2">
        {pharmacies.map((ph, i) => {
          const name = (ph.name ?? 'Pharmacy') as string;
          const address = (ph.address ?? '') as string;
          const distance = ph.distance as number | undefined;
          const networkStatus = (ph.network_status ?? 'in_network') as string;
          const fulfillmentType = (ph.fulfillment_type ?? 'retail') as string;
          const phone = (ph.phone ?? '') as string;
          const hours = (ph.hours ?? '') as string;
          const isPreferred = networkStatus === 'preferred';

          return (
            <div
              key={i}
              className={`rounded-lg border p-3 space-y-2 ${
                isPreferred
                  ? 'border-yellow-500/30 bg-yellow-500/5'
                  : 'border-white/5 bg-white/[0.02]'
              }`}
            >
              <div className="flex items-center justify-between">
                <div className="flex items-center gap-2">
                  <span className="text-xs font-medium text-gray-200">{name}</span>
                  {isPreferred && (
                    <span className="flex items-center gap-0.5 text-[9px] px-1.5 py-0.5 rounded bg-yellow-500/20 text-yellow-300 border border-yellow-500/30">
                      <Star className="w-2.5 h-2.5" /> Preferred
                    </span>
                  )}
                  <NetworkBadge status={networkStatus} />
                </div>
                {distance != null && (
                  <span className="text-[10px] text-gray-500">{distance.toFixed(1)} mi</span>
                )}
              </div>

              <div className="flex flex-wrap gap-3 text-[10px] text-gray-500">
                {address && (
                  <span className="flex items-center gap-1">
                    <MapPin className="w-2.5 h-2.5" /> {address}
                  </span>
                )}
                {phone && (
                  <span className="flex items-center gap-1">
                    <Phone className="w-2.5 h-2.5" /> {phone}
                  </span>
                )}
                {hours && (
                  <span className="flex items-center gap-1">
                    <Clock className="w-2.5 h-2.5" /> {hours}
                  </span>
                )}
              </div>

              <div className="flex items-center gap-1.5">
                <FulfillmentBadge type={fulfillmentType} />
              </div>
            </div>
          );
        })}
      </div>
    </div>
  );
}

function NetworkBadge({ status }: { status: string }) {
  const styles: Record<string, string> = {
    in_network: 'bg-green-500/20 text-green-300 border-green-500/30',
    preferred: 'bg-yellow-500/20 text-yellow-300 border-yellow-500/30',
    out_of_network: 'bg-red-500/20 text-red-300 border-red-500/30',
  };
  const labels: Record<string, string> = {
    in_network: 'In-Network',
    preferred: 'Preferred',
    out_of_network: 'Out-of-Network',
  };

  return (
    <span className={`text-[9px] px-1.5 py-0.5 rounded border ${styles[status] ?? styles.in_network}`}>
      {labels[status] ?? status}
    </span>
  );
}

function FulfillmentBadge({ type }: { type: string }) {
  const icons: Record<string, React.FC<{ className?: string }>> = {
    retail: Store,
    mail_order: Truck,
    specialty: Star,
  };
  const Icon = icons[type] ?? Store;

  return (
    <span className="flex items-center gap-1 text-[9px] px-1.5 py-0.5 rounded bg-white/5 text-gray-400 border border-white/10">
      <Icon className="w-2.5 h-2.5" />
      {type.replace('_', ' ')}
    </span>
  );
}
