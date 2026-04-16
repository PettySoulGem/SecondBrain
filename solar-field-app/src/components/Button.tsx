import { Pressable, Text } from "react-native";
import type { PressableProps } from "react-native";

type Variant = "primary" | "secondary" | "ghost";

interface ButtonProps extends PressableProps {
  title: string;
  variant?: Variant;
}

const VARIANTS: Record<Variant, { bg: string; text: string }> = {
  primary: { bg: "bg-brand", text: "text-white" },
  secondary: { bg: "bg-neutral-200", text: "text-neutral-900" },
  ghost: { bg: "bg-transparent", text: "text-brand-dark" },
};

export function Button({ title, variant = "primary", disabled, ...rest }: ButtonProps) {
  const v = VARIANTS[variant];
  return (
    <Pressable
      {...rest}
      disabled={disabled}
      className={`${v.bg} rounded-2xl px-5 py-4 items-center justify-center ${
        disabled ? "opacity-50" : ""
      }`}
    >
      <Text className={`${v.text} font-semibold text-base`}>{title}</Text>
    </Pressable>
  );
}
