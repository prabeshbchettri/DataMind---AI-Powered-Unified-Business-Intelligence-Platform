import type { ReactNode } from "react";
import {
  CircleCheck,
  Info,
  OctagonAlert,
  TriangleAlert,
  type LucideIcon,
} from "lucide-react";

import { cn } from "@/lib/cn";

type AlertVariant = "info" | "success" | "warning" | "danger";

type AlertProps = {
  variant?: AlertVariant;
  title: string;
  children?: ReactNode;
  className?: string;
};

const variantConfig: Record<
  AlertVariant,
  { container: string; icon: string; Icon: LucideIcon }
> = {
  info: {
    container: "border-info/30 bg-info/5",
    icon: "text-info",
    Icon: Info,
  },
  success: {
    container: "border-success/30 bg-success/5",
    icon: "text-success",
    Icon: CircleCheck,
  },
  warning: {
    container: "border-warning/30 bg-warning/5",
    icon: "text-warning",
    Icon: TriangleAlert,
  },
  danger: {
    container: "border-danger/30 bg-danger/5",
    icon: "text-danger",
    Icon: OctagonAlert,
  },
};

export function Alert({ variant = "info", title, children, className }: AlertProps) {
  const config = variantConfig[variant];
  const role = variant === "danger" || variant === "warning" ? "alert" : "status";

  return (
    <div
      role={role}
      className={cn(
        "flex gap-3 rounded-xl border p-4 text-sm",
        config.container,
        className,
      )}
    >
      <config.Icon
        size={18}
        className={cn("mt-0.5 shrink-0", config.icon)}
        aria-hidden="true"
      />
      <div className="space-y-1">
        <p className="font-medium text-moon-100">{title}</p>
        {children ? <div className="leading-6 text-moon-300">{children}</div> : null}
      </div>
    </div>
  );
}
