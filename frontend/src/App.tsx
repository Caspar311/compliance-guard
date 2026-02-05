import { useEffect, useState } from 'react';
import { AssetForm } from './components/AssetForm';
import { AssetCard } from './components/AssetCard';
import { ProjectList } from './components/ProjectList';
import { StandardsManager } from './components/StandardsManager';
import { ComplianceAudit } from './components/ComplianceAudit';
import { assetsApi, type Asset } from './api/client';
import { UserCircleIcon, ShieldCheckIcon, ArrowLeftIcon } from '@heroicons/react/24/solid';

function App() {
  const [currentProjectId, setCurrentProjectId] = useState<string | null>(null);
  const [view, setView] = useState<'projects' | 'standards' | 'dashboard'>('projects');

  const [assets, setAssets] = useState<Asset[]>([]);
  const [loading, setLoading] = useState(false);
  const [selectedAssetForAudit, setSelectedAssetForAudit] = useState<Asset | null>(null);

  // Fetch assets whenever currentProjectId changes (if set)
  const fetchAssets = async () => {
    if (!currentProjectId) return;

    setLoading(true);
    try {
      const data = await assetsApi.getAll(currentProjectId);
      setAssets(data);
    } catch (error) {
      console.error('Failed to fetch assets:', error);
    } finally {
      setLoading(false);
    }
  };

  useEffect(() => {
    if (currentProjectId) {
      setView('dashboard');
      fetchAssets();
    } else {
      if (view === 'dashboard') setView('projects'); // Reset to projects if ID is clear
      setAssets([]);
    }
  }, [currentProjectId]); // Removed view from dependency array to avoid loops, let handlers set view

  const handleDelete = async (id: string) => {
    try {
      await assetsApi.delete(id);
      setAssets(prev => prev.filter(asset => asset.id !== id));
    } catch (error) {
      console.error('Failed to delete asset:', error);
      alert('Fehler beim Löschen des Assets.');
    }
  };

  const handleAssetCreated = () => {
    fetchAssets();
  };

  // --- Views ---

  const renderContent = () => {
    switch (view) {
      case 'standards':
        return <StandardsManager />;
      case 'projects':
        return <ProjectList onSelectProject={setCurrentProjectId} />;
      case 'dashboard':
      default:
        if (!currentProjectId) return <ProjectList onSelectProject={setCurrentProjectId} />;
        return (
          <>
            <button
              onClick={() => setCurrentProjectId(null)}
              className="mb-6 flex items-center gap-2 text-slate-500 hover:text-indigo-600 transition-colors font-medium text-sm"
            >
              <ArrowLeftIcon className="h-4 w-4" />
              Zurück zur Übersicht
            </button>

            <div className="grid grid-cols-1 md:grid-cols-2 lg:grid-cols-3 xl:grid-cols-4 gap-6">

              {/* Create Asset Form */}
              <div className="md:col-span-2 row-span-2">
                <AssetForm
                  projectId={currentProjectId}
                  onAssetCreated={handleAssetCreated}
                />
              </div>

              {/* Asset List */}
              {loading ? (
                <div className="col-span-full text-center text-slate-400 py-10">Lade Assets...</div>
              ) : (
                assets.map(asset => (
                  <AssetCard
                    key={asset.id}
                    asset={asset}
                    onDelete={handleDelete}
                    onOpenAudit={(asset) => setSelectedAssetForAudit(asset)}
                  />
                ))
              )}
            </div>

            {selectedAssetForAudit && (
              <ComplianceAudit
                asset={selectedAssetForAudit}
                onClose={() => setSelectedAssetForAudit(null)}
              />
            )}
          </>
        );
    }
  };

  return (
    <div className="min-h-screen bg-[#fdfbff] text-slate-900 font-sans selection:bg-indigo-100">
      <header className="px-6 py-4 flex items-center justify-between sticky top-0 bg-[#fdfbff]/80 backdrop-blur-md z-50">
        <div
          className="flex items-center gap-3 cursor-pointer"
          onClick={() => { setCurrentProjectId(null); setView('projects'); }}
        >
          <ShieldCheckIcon className="h-8 w-8 text-indigo-600" />
          <span className="text-2xl font-bold tracking-tight text-slate-800">ComplianceGuard</span>
        </div>

        <div className="flex items-center gap-6">
          <nav className="hidden md:flex items-center gap-6 text-sm font-medium">
            <button
              onClick={() => { setCurrentProjectId(null); setView('projects'); }}
              className={`${view === 'projects' || view === 'dashboard' ? 'text-indigo-600' : 'text-slate-500 hover:text-indigo-600'} transition-colors`}
            >
              Projekte
            </button>
            <button
              onClick={() => { setCurrentProjectId(null); setView('standards'); }}
              className={`${view === 'standards' ? 'text-indigo-600' : 'text-slate-500 hover:text-indigo-600'} transition-colors`}
            >
              Bibliothek / Standards
            </button>
          </nav>
          <UserCircleIcon className="h-10 w-10 text-slate-400 hover:text-indigo-600 transition-colors cursor-pointer" />
        </div>
      </header>

      <main className="p-6 max-w-[1600px] mx-auto">
        {renderContent()}
      </main>
    </div>
  );
}

export default App;
