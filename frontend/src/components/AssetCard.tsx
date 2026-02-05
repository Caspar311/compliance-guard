import { TrashIcon, ServerStackIcon, ShieldCheckIcon } from '@heroicons/react/24/outline';
import type { Asset } from '../api/client';

interface AssetCardProps {
    asset: Asset;
    onDelete: (id: string) => void;
    onOpenAudit: (asset: Asset) => void;
}

export function AssetCard({ asset, onDelete, onOpenAudit }: AssetCardProps) {
    const handleDeleteClick = (e: React.MouseEvent) => {
        e.stopPropagation();
        if (window.confirm('Asset wirklich löschen?')) {
            onDelete(asset.id);
        }
    };

    return (
        <div className="bg-indigo-50 rounded-[2rem] p-8 flex flex-col justify-between h-64 hover:bg-indigo-100 transition-colors group relative">
            <div className="flex justify-between items-start">
                <div className="bg-white p-3 rounded-2xl shadow-sm group-hover:scale-110 transition-transform">
                    <ServerStackIcon className="h-6 w-6 text-indigo-600" />
                </div>
                <span className="bg-indigo-200 text-indigo-800 text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                    {asset.criticality.replace('_', ' ')}
                </span>
            </div>

            <div>
                <h3 className="text-xl font-bold text-slate-800 mb-1 truncate" title={asset.name}>{asset.name}</h3>
                <p className="text-slate-500 text-sm line-clamp-2" title={asset.description}>
                    {asset.description}
                </p>
            </div>

            <div className="absolute bottom-6 right-6 flex gap-2">
                <button
                    onClick={() => onOpenAudit(asset)}
                    className="text-indigo-600 hover:text-indigo-800 transition-colors p-1 rounded-full hover:bg-white/50"
                    title="Compliance Audit öffnen"
                >
                    <ShieldCheckIcon className="h-5 w-5" />
                </button>
                <button
                    onClick={handleDeleteClick}
                    className="text-slate-400 hover:text-rose-500 transition-colors p-1 rounded-full hover:bg-white/50"
                    title="Löschen"
                >
                    <TrashIcon className="h-5 w-5" />
                </button>
            </div>
        </div>
    );
}
