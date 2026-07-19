import { apiClient } from './apiClient';

export async function createTranslation(inputText) {
  const { data } = await apiClient.post('/translations', { input_text: inputText });
  return data;
}

export async function getTranslation(id) {
  const { data } = await apiClient.get(`/translations/${id}`);
  return data;
}
