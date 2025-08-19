import { Request, Response, NextFunction } from "express";
import jwt, { JwtPayload } from "jsonwebtoken";

interface DecodedToken extends JwtPayload {
    identity: number; // Flask-JWT-Extended uses 'identity' instead of 'sub'
    role?: string;
}

declare global {
    namespace Express {
        interface Request {
            user?: {
                id: number;
                role: string;
            }
        }
    }
}

export const authMiddleware = (allowedRoles: string[] = []) => {
    return async (req: Request, res: Response, next: NextFunction): Promise<void> => {
        const authHeader = req.headers.authorization;
        
        if (!authHeader || !authHeader.startsWith("Bearer ")) {
            res.status(401).json({ message: "Unauthorized - No token provided" });
            return;
        }

        const token = authHeader.split(" ")[1];

        try {
            // Get JWT secret from environment variables (must match Flask app)
            const jwtSecret = process.env.JWT_SECRET_KEY;
            
            if (!jwtSecret) {
                res.status(500).json({ message: "JWT secret not configured" });
                return;
            }
            
            // Verify the token (not just decode)
            const decoded = jwt.verify(token, jwtSecret) as DecodedToken;
            
            // For Flask-JWT-Extended, user ID is in 'identity' field
            const userId = decoded.identity;
            
            if (!userId) {
                res.status(401).json({ message: "Invalid token - no user identity" });
                return;
            }

            // Fetch user from database to get role (you'll need to implement this)
            // For now, we'll use a simplified approach
            req.user = {
                id: userId,
                role: decoded.role || "tenant" // Default role if not in token
            };

            // Check role access if roles are specified
            if (allowedRoles.length > 0) {
                const userRole = req.user.role.toLowerCase();
                const hasAccess = allowedRoles.map(role => role.toLowerCase()).includes(userRole);
                
                if (!hasAccess) {
                    res.status(403).json({ message: "Access Denied - Insufficient permissions" });
                    return;
                }
            }

            next();
        } catch (err) {
            console.error("JWT verification failed:", err);
            if (err instanceof jwt.TokenExpiredError) {
                res.status(401).json({ message: "Token expired" });
            } else if (err instanceof jwt.JsonWebTokenError) {
                res.status(401).json({ message: "Invalid token" });
            } else {
                res.status(401).json({ message: "Token verification failed" });
            }
            return;
        }
    };
};