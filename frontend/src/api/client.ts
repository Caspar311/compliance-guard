import axios from 'axios';

export const apiClient = axios.create({
    baseURL: 'http://localhost:8000/api/v1',
    headers: {
        'Content-Type': 'application/json',
    },
});

export interface Project {
    id: string;
    name: string;
    description: string;
    framework: string;
    standard_id?: string;
    created_at: string;
}

export interface Asset {
    id: string;
    name: string;
    description: string;
    location: string;
    owner: string;
    criticality: 'NON_CRITICAL' | 'IMPORTANT' | 'ESSENTIAL';
    created_at: string;
    project_id: string;
}

export const projectsApi = {
    getAll: async () => {
        const response = await apiClient.get<Project[]>('/projects/');
        return response.data;
    },
    create: async (data: { name: string; framework?: string; standard_id?: string }) => {
        const response = await apiClient.post<Project>('/projects/', data);
        return response.data;
    }
};

export const assetsApi = {
    getAll: async (projectId?: string) => {
        // If projectId is provided, use it as query param
        const url = projectId ? `/assets/?project_id=${projectId}` : '/assets/';
        const response = await apiClient.get<Asset[]>(url);
        return response.data;
    },
    delete: async (id: string) => {
        await apiClient.delete(`/assets/${id}`);
    },
    create: async (data: any) => {
        const response = await apiClient.post<Asset>('/assets/', data);
        return response.data;
    },
    suggestCriticality: async (description: string) => {
        const response = await apiClient.post<string>('/assets/suggest-criticality', { description });
        return response.data;
    }
};

export interface Standard {
    id: string;
    name: string;
    version: string;
    description?: string;
}

export const standardsApi = {
    getAll: async () => {
        const response = await apiClient.get<Standard[]>('/standards/');
        return response.data;
    },
    import: async (file: File, name: string, version: string) => {
        const formData = new FormData();
        formData.append('file', file);
        // formData.append('name', name); // Not yet supported in backend endpoint directly as form param unless we change backend. 
        // Backend text says: name: str = "Imported Standard" as query param? No, it's Form/Query. 
        // Let's check backend endpoint signature: 
        // async def import_standard_csv(file: UploadFile = File(...), name: str = "Imported Standard", version: str = "1.0", ...):
        // These are query params by default in FastAPI if not specified as Form. 
        // Let's send them as query params for now to match default behavior or FormData if backend expects Form.
        // Given `name: str = "..."` without `= Form(...)`, FastAPI treats them as Query params if not Pydantic model.

        const response = await apiClient.post(`/standards/import?name=${encodeURIComponent(name)}&version=${encodeURIComponent(version)}`, formData, {
            headers: {
                'Content-Type': 'multipart/form-data',
            }
        });
        return response.data;
    }
};
