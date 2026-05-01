import { createSlice } from '@reduxjs/toolkit';

// This perfectly matches your Python backend state!
const initialState = {
  hcp_name: '',
  interaction_type: 'Meeting',
  date: '',
  time: '',
  topics_discussed: '',
  materials_shared: [],
  samples_distributed: [],
  sentiment: '',
  follow_up_actions: []
};

const interactionSlice = createSlice({
  name: 'interaction',
  initialState,
  reducers: {
    // This is the magic function that will overwrite the form when the AI responds
    updateForm: (state, action) => {
      return { ...state, ...action.payload };
    }
  }
});

export const { updateForm } = interactionSlice.actions;
export default interactionSlice.reducer;