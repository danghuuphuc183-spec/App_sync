"use client";

import * as React from "react";
import Link from "next/link";
import { ScanFace } from "lucide-react";
import { readOnboarding } from "@/features/onboarding/onboarding";
import { checkFaceGate, type FaceVerificationRecord, type GatedAction, type PersonForGate } from "@/features/verification/face-policy";
import { FACE_RECORD_EVENT, loadFaceRecord } from "@/features/verification/face-store";

/** Đọc giới tính & kết quả xác minh hiện tại; tự cập nhật khi xác minh xong ở màn khác */
export function useFaceGate() {
  const [state, setState] = React.useState<{ person: PersonForGate; record: FaceVerificationRecord } | null>(null);
  React.useEffect(() => {
    const read = () => setState({ person: { gender: readOnboarding()?.gender ?? "unspecified" }, record: loadFaceRecord() });
    read();
    window.addEventListener(FACE_RECORD_EVENT, read);
    window.addEventListener("storage", read);
    return () => {
      window.removeEventListener(FACE_RECORD_EVENT, read);
      window.removeEventListener("storage", read);
    };
  }, []);
  const check = React.useCallback(
    (action: GatedAction) => (state ? checkFaceGate(action, state.person, state.record) : { ok: true, reasonVi: "" }),
    [state]
  );
  return { check, gender: state?.person.gender ?? "unspecified" };
}

export function verifyHref() {
  const here = typeof window === "undefined" ? "/" : window.location.pathname + window.location.search;
  return `/xac-minh-khuon-mat?next=${encodeURIComponent(here)}`;
}

export function FaceGateNotice({ reasonVi }: { reasonVi: string }) {
  return (
    <div role="alert" data-testid="face-gate-notice" className="flex items-start gap-2.5 rounded-xl border border-amber-400/50 bg-amber-50 p-3 text-[12.5px] text-amber-900 dark:bg-amber-400/10 dark:text-amber-100">
      <ScanFace className="mt-0.5 h-4 w-4 shrink-0" />
      <span className="flex-1">
        {reasonVi}{" "}
        <Link href={verifyHref()} className="font-bold underline">
          Xác minh ngay (15 giây)
        </Link>
      </span>
    </div>
  );
}
