const API_BASE_URL = 'http://localhost:8000/api';

export const api = {
  async chat(message) {
    const response = await fetch(`${API_BASE_URL}/chat`, {
      method: 'POST',
      headers: {
        'Content-Type': 'application/json',
      },
      body: JSON.stringify({ message }),
    });
    
    if (!response.ok) {
      throw new Error('Network response was not ok');
    }
    return response.json();
  },

  async clearMemory() {
    const response = await fetch(`${API_BASE_URL}/chat/memory`, {
      method: 'DELETE',
    });
    return response.json();
  }
};
