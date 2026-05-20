import { create } from "zustand";

type FieldStore = {
  selectedFieldId: string | null;
  setSelectedFieldId: (fieldId: string | null) => void;
  clearSelectedFieldId: () => void;
};

export const useFieldStore = create<FieldStore>((set) => ({
  selectedFieldId: null,
  setSelectedFieldId: (fieldId) => set({ selectedFieldId: fieldId }),
  clearSelectedFieldId: () => set({ selectedFieldId: null })
}));
