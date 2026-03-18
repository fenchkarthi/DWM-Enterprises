// Structured logger compliant with SKILL.md rules
// Wraps console methods but allows future integration with Datadog/Sentry/AppInsights

export const logger = {
    info: (message: string, context?: Record<string, any>) => {
        console.info(JSON.stringify({ level: 'INFO', message, timestamp: new Date().toISOString(), ...context }));
    },
    warn: (message: string, context?: Record<string, any>) => {
        console.warn(JSON.stringify({ level: 'WARN', message, timestamp: new Date().toISOString(), ...context }));
    },
    error: (message: string, error?: any, context?: Record<string, any>) => {
        console.error(JSON.stringify({
            level: 'ERROR',
            message,
            error: error?.message || error,
            stack: error?.stack,
            timestamp: new Date().toISOString(),
            ...context
        }));
    },
    debug: (message: string, context?: Record<string, any>) => {
        // Only log debug in dev mode
        if (import.meta.env.DEV) {
            console.debug(JSON.stringify({ level: 'DEBUG', message, timestamp: new Date().toISOString(), ...context }));
        }
    }
};
