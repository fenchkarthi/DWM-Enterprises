import i18n from 'i18next';
import { initReactI18next } from 'react-i18next';

// Placeholder empty translations. Will flesh out later.
const resources = {
    en: {
        translation: {
            "app.title": "DWM Operations",
            "common.loading": "Loading...",
            "common.error": "An error occurred",
            "common.actions.save": "Save",
            "common.actions.cancel": "Cancel",
            "common.actions.delete": "Delete",
            "common.actions.edit": "Edit",
        }
    }
};

i18n
    .use(initReactI18next)
    .init({
        resources,
        lng: 'en', // default language
        fallbackLng: 'en',
        interpolation: {
            escapeValue: false // React already escapes values
        }
    });

export default i18n;
