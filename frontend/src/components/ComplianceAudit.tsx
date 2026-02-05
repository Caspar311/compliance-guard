import { useEffect, useState } from 'react';
import { XMarkIcon, CheckCircleIcon, ExclamationTriangleIcon } from '@heroicons/react/24/outline';
import { apiClient, type Asset } from '../api/client';

interface ComplianceAuditProps {
    asset: Asset;
    onClose: () => void;
}

interface RequirementStatus {
    id: string;
    code: string;
    description: string;
    status: 'OPEN' | 'PASSED' | 'FAILED';
    comment?: string;
}

export function ComplianceAudit({ asset, onClose }: ComplianceAuditProps) {
    const [requirements, setRequirements] = useState<RequirementStatus[]>([]);
    const [loading, setLoading] = useState(false);

    useEffect(() => {
        loadStatus();
    }, [asset.id]);

    const loadStatus = async () => {
        setLoading(true);
        try {
            // This endpoint will be implemented in the backend step
            const response = await apiClient.get<RequirementStatus[]>(`/assets/${asset.id}/compliance-status`);
            setRequirements(response.data);
        } catch (error) {
            console.error('Failed to load compliance status', error);
            // Fallback for demo/dev until backend is ready
            setRequirements([]);
        } finally {
            setLoading(false);
        }
    };

    return (
        <div className="fixed inset-0 bg-slate-900/40 backdrop-blur-sm z-[100] flex items-center justify-center p-4">
            <div className="bg-white rounded-[2rem] w-full max-w-4xl max-h-[90vh] shadow-2xl flex flex-col animate-in fade-in zoom-in duration-200">
                {/* Header */}
                <div className="p-8 border-b border-slate-100 flex justify-between items-center bg-slate-50/50 rounded-t-[2rem]">
                    <div>
                        <div className="flex items-center gap-3 mb-2">
                            <span className="bg-indigo-100 text-indigo-700 text-xs font-bold px-3 py-1 rounded-full uppercase tracking-wider">
                                Audit
                            </span>
                            <span className="text-slate-400 text-sm">für Asset</span>
                        </div>
                        <h2 className="text-2xl font-bold text-slate-800">{asset.name}</h2>
                    </div>
                    <button
                        onClick={onClose}
                        className="p-2 hover:bg-slate-200 rounded-full transition-colors text-slate-500"
                    >
                        <XMarkIcon className="h-6 w-6" />
                    </button>
                </div>

                {/* Body */}
                <div className="p-8 overflow-y-auto flex-1">
                    {loading ? (
                        <div className="text-center py-10 text-slate-400">Lade Compliance-Status...</div>
                    ) : requirements.length === 0 ? (
                        <div className="text-center py-10">
                            <p className="text-slate-500 mb-2">Keine Requirements gefunden.</p>
                            <p className="text-sm text-slate-400">Hat das Projekt einen Standard zugewiesen?</p>
                        </div>
                    ) : (
                        <div className="space-y-4">
                            {requirements.map(req => (
                                <div key={req.id} className="border border-slate-100 rounded-xl p-4 flex gap-4 hover:bg-slate-50 transition-colors">
                                    <div className="mt-1">
                                        {req.status === 'PASSED' && <CheckCircleIcon className="h-6 w-6 text-emerald-500" />}
                                        {req.status === 'FAILED' && <XMarkIcon className="h-6 w-6 text-rose-500" />}
                                        {req.status === 'OPEN' && <ExclamationTriangleIcon className="h-6 w-6 text-amber-500" />}
                                    </div>
                                    <div className="flex-1">
                                        <div className="flex justify-between items-start mb-1">
                                            <span className="font-mono text-xs text-slate-500 bg-slate-100 px-2 py-0.5 rounded">{req.code}</span>
                                            <span className={`text-xs font-bold px-2 py-0.5 rounded uppercase ${req.status === 'PASSED' ? 'bg-emerald-100 text-emerald-700' :
                                                    req.status === 'FAILED' ? 'bg-rose-100 text-rose-700' :
                                                        'bg-amber-100 text-amber-700'
                                                }`}>{req.status}</span>
                                        </div>
                                        <p className="text-slate-700 text-sm leading-relaxed">{req.description}</p>
                                    </div>
                                </div>
                            ))}
                        </div>
                    )}
                </div>
            </div>
        </div>
    );
}
