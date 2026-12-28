// Public build settings only. Never put credentials or private addresses here.
export const site = {
  operator: import.meta.env.VITE_OPERATOR_NAME?.trim(),
  address: import.meta.env.VITE_BUSINESS_ADDRESS?.trim(),
  registration: import.meta.env.VITE_REGISTRATION_DETAILS?.trim(),
  email: import.meta.env.VITE_SUPPORT_EMAIL?.trim(),
  privacy: import.meta.env.VITE_PRIVACY_EMAIL?.trim(),
  issues: 'https://github.com/ohi07/DataLens/issues'
}
