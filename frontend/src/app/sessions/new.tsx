import { useLocalSearchParams } from "expo-router";
import { CreateSessionScreen, type SessionLink } from "@/features/sessions";

export default function NewSession() {
  const link = useLocalSearchParams<SessionLink>();
  return <CreateSessionScreen key={JSON.stringify(link)} {...link} />;
}
