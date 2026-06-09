const API_BASE = '/api';

export async function uploadFile(file) {
  const formData = new FormData();
  formData.append('file', file);

  const response = await fetch(`${API_BASE}/upload`, {
    method: 'POST',
    body: formData,
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || '上传失败');
  }

  return response.json();
}

export async function getTasks() {
  const response = await fetch(`${API_BASE}/tasks`);
  if (!response.ok) {
    throw new Error('获取任务列表失败');
  }
  return response.json();
}

export async function createTask(novelFile, videoType, params) {
  const response = await fetch(`${API_BASE}/tasks`, {
    method: 'POST',
    headers: {
      'Content-Type': 'application/json',
    },
    body: JSON.stringify({ novelFile, videoType, params }),
  });

  if (!response.ok) {
    const error = await response.json();
    throw new Error(error.error || '创建任务失败');
  }

  return response.json();
}

export async function getTaskStatus(taskId) {
  const response = await fetch(`${API_BASE}/tasks/${taskId}/status`);
  if (!response.ok) {
    throw new Error('获取任务状态失败');
  }
  return response.json();
}

export async function getTask(taskId) {
  const response = await fetch(`${API_BASE}/tasks/${taskId}`);
  if (!response.ok) {
    throw new Error('获取任务详情失败');
  }
  return response.json();
}

export async function deleteTask(taskId) {
  const response = await fetch(`${API_BASE}/tasks/${taskId}`, {
    method: 'DELETE',
  });

  if (!response.ok) {
    throw new Error('删除任务失败');
  }

  return response.json();
}

export function getVideoUrl(filename) {
  return `${API_BASE}/download/${filename}`;
}
