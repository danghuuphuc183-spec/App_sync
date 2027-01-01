"use client";

import * as React from "react";
import { canSignUpWithoutEmailConfirm, getSupabaseBrowserClient, isSupabaseConfigured } from "@/lib/supabase/client";
import { normalizeVnPhone } from "@/features/auth/accounts";
import { isPilotPhoneEmail, isValidPin, pilotPhoneEmail, signUpErrorVi } from "@/features/auth/pilot-auth";

export interface UserPermissions {
  camera: boolean;
  gps: boolean;
  notifications: boolean;
}

export interface ConnectedApps {
  strava: boolean;
  appleHealth: boolean;
  garmin: boolean;
  coros: boolean;
  whoop: boolean;
  googleFit: boolean;
  nikeRunClub: boolean;
  samsungHealth?: boolean;
  healthConnect?: boolean;
  hevy?: boolean;
  huaweiHealth?: boolean;
  polar?: boolean;
}

export interface UserSportsProfile {
  preferredSports: string[];
  fitnessGoal: string;
  runningPace: string;
  maxDistance: string;
  gymExperience: string;
  racketLevel: string;
  preferredTime: string;
  workoutFrequency: string;
  preferredArea: string;
  buddyStyle: string;
  privacyZoneEnabled: boolean;
}

export interface UserProfile {
  id: string;
  name: string;
  handle: string;
  email: string;
  phone: string;
  avatar: string;
  authProvider: "email" | "phone" | "facebook" | "google" | "apple" | "strava";
  trustScore: number;
  tier: "Vàng" | "Kim Cương" | "Bạc";
  isSurveyCompleted: boolean;
  biometricEnabled: boolean;
  securityPinEnabled: boolean;
  securityPin?: string;
  permissions: UserPermissions;
  connectedApps: ConnectedApps;
  sportsProfile: UserSportsProfile;
}

interface AuthContextType {
  user: UserProfile | null;
  isAuthenticated: boolean;
  isLoading: boolean;
  /** Đăng nhập tài khoản đã có bằng SĐT + PIN. Trả về needsOnboarding nếu chưa thiết lập hồ sơ. */
  signInWithPhone: (phone: string, pin: string) => Promise<{ needsOnboarding: boolean }>;
  /** Tạo tài khoản mới bằng SĐT + PIN + tên (thử nghiệm, chưa cần OTP) */
  signUpWithPhone: (data: { phone: string; pin: string; name: string }) => Promise<void>;
  /** Chuyển sang trang đăng nhập Google thật (Supabase OAuth). Không bao giờ dùng tài khoản mẫu. */
  loginWithGoogle: () => Promise<void>;
  logout: () => void;
  updateSurvey: (profile: Partial<UserSportsProfile>) => void;
  updateProfile: (data: Partial<UserProfile>) => void;
  /** Lưu toàn bộ kết quả onboarding trong MỘT lần ghi (tránh ghi đè lẫn nhau) */
  completeOnboarding: (data: {
    name?: string;
    sportsProfile: Partial<UserSportsProfile>;
    permissions: Partial<UserPermissions>;
    connectedApps: Partial<ConnectedApps>;
  }) => void;
  updatePermissions: (perms: Partial<UserPermissions>) => void;
  toggleAppConnection: (app: keyof ConnectedApps, state?: boolean) => void;
  toggleBiometric: () => void;
  togglePrivacyZone: () => void;
  setSecurityPin: (pin: string) => void;
}

/** Tài khoản mẫu: CHỈ dùng khi chạy trên máy với NEXT_PUBLIC_DEMO_AUTOLOGIN=true và không có Supabase */
const DEMO_USER: UserProfile = {
  id: "usr_demo_local",
  name: "Người dùng mẫu",
  handle: "nguoi_dung_mau",
  email: "",
  phone: "",
  avatar: "",
  authProvider: "phone",
  trustScore: 7,
  tier: "Bạc",
  isSurveyCompleted: true,
  biometricEnabled: false,
  securityPinEnabled: false,
  permissions: { camera: false, gps: false, notifications: false },
  connectedApps: { strava: false, appleHealth: false, garmin: false, coros: false, whoop: false, googleFit: false, nikeRunClub: false },
  sportsProfile: {
    preferredSports: [],
    fitnessGoal: "",
    runningPace: "",
    maxDistance: "",
    gymExperience: "",
    racketLevel: "",
    preferredTime: "",
    workoutFrequency: "",
    preferredArea: "",
    buddyStyle: "",
    privacyZoneEnabled: true,
  },
};

/** Hồ sơ trống cho người dùng mới: điểm uy tín khởi đầu 7, chưa kết nối gì, chưa cấp quyền gì */
export function blankProfile(base: Pick<UserProfile, "id" | "name" | "email" | "phone" | "authProvider"> & { avatar?: string }): UserProfile {
  const handle = (base.name || "vdv")
    .normalize("NFD").replace(/[\u0300-\u036f]/g, "").replace(/đ/gi, "d")
    .toLowerCase().replace(/[^a-z0-9]+/g, "_").replace(/^_|_$/g, "") || "vdv";
  return {
    ...DEMO_USER,
    ...base,
    avatar: base.avatar ?? "",
    handle,
    isSurveyCompleted: false,
    sportsProfile: { ...DEMO_USER.sportsProfile },
    permissions: { ...DEMO_USER.permissions },
    connectedApps: { ...DEMO_USER.connectedApps },
  };
}

const AuthContext = React.createContext<AuthContextType | undefined>(undefined);

const STORAGE_KEY = "sync_sport_auth_session_v1";
const LOGGED_OUT_KEY = "sync_sport_logged_out_flag";
const LOCAL_ACCOUNTS_KEY = "sync.pilot.local-accounts.v1";

/** Dữ liệu cá nhân lưu trên máy (hồ sơ tập, xác minh khuôn mặt, kèo…): xoá khi đổi sang tài khoản khác trên cùng máy */
export function clearOtherUsersLocalData(keep: string[] = [STORAGE_KEY, LOCAL_ACCOUNTS_KEY]) {
  if (typeof window === "undefined") return;
  try {
    const keys: string[] = [];
    for (let i = 0; i < window.localStorage.length; i++) {
      const k = window.localStorage.key(i);
      if (k && /^sync[._]/.test(k) && !keep.includes(k)) keys.push(k);
    }
    keys.forEach((k) => window.localStorage.removeItem(k));
  } catch {
    /* bỏ qua */
  }
}

/**
 * Bản cũ tự lưu phiên tài khoản mẫu cho mọi người mở web. Các phiên đó không còn được dùng.
 */
export function isLeftoverDemoSession(stored: Pick<UserProfile, "id">, demoAutologin: boolean): boolean {
  return !demoAutologin && ["usr_athlete_01", "usr_athlete_danghuuphuc", DEMO_USER.id].includes(stored.id);
}

const demoAutologin = () => process.env.NEXT_PUBLIC_DEMO_AUTOLOGIN === "true";

interface SynesisProfileRow {
  id: string;
  display_name?: string;
  email?: string | null;
  phone?: string | null;
  auth_provider?: string;
  name_completed?: boolean;
  onboarding_completed?: boolean;
}

function readStoredUser(): UserProfile | null {
  try {
    const raw = window.localStorage.getItem(STORAGE_KEY);
    if (!raw) return null;
    const parsed = JSON.parse(raw) as UserProfile;
    if (!parsed?.id || isLeftoverDemoSession(parsed, demoAutologin())) return null;
    return parsed;
  } catch {
    return null;
  }
}

/* ---------- Chế độ chạy trên máy (không có Supabase): tài khoản lưu trong trình duyệt ---------- */
type LocalAccount = { id: string; name: string; pin: string; onboarded: boolean };
function readLocalAccounts(): Record<string, LocalAccount> {
  try {
    return JSON.parse(window.localStorage.getItem(LOCAL_ACCOUNTS_KEY) || "{}");
  } catch {
    return {};
  }
}
function writeLocalAccounts(a: Record<string, LocalAccount>) {
  window.localStorage.setItem(LOCAL_ACCOUNTS_KEY, JSON.stringify(a));
}

export function AuthProvider({ children }: { children: React.ReactNode }) {
  const [user, setUser] = React.useState<UserProfile | null>(null);
  const [isLoading, setIsLoading] = React.useState(true);

  const saveUser = React.useCallback((updatedUser: UserProfile | null) => {
    setUser(updatedUser);
    try {
      if (updatedUser) {
        const prev = readStoredUser();
        if (prev && prev.id !== updatedUser.id) clearOtherUsersLocalData();
        window.localStorage.removeItem(LOGGED_OUT_KEY);
        window.localStorage.setItem(STORAGE_KEY, JSON.stringify(updatedUser));
      } else {
        window.localStorage.setItem(LOGGED_OUT_KEY, "true");
        window.localStorage.removeItem(STORAGE_KEY);
      }
    } catch (e) {
      console.error("Storage error:", e);
    }
  }, []);

  /** Dựng hồ sơ từ tài khoản Supabase — mỗi người một id riêng, không bao giờ rơi về tài khoản của người khác */
  const userFromAuth = React.useCallback(async (authUser: import("@supabase/supabase-js").User) => {
    const supabase = getSupabaseBrowserClient();
    let profile: SynesisProfileRow | null = null;
    try {
      const { data, error } = await supabase.from("synesis_profiles").select("*").eq("id", authUser.id).maybeSingle();
      if (!error && data) profile = data as SynesisProfileRow;
    } catch (err) {
      console.warn("Không đọc được synesis_profiles:", err);
    }
    const meta = (authUser.user_metadata || {}) as Record<string, string | undefined>;
    const rawEmail = (authUser.email || "").toLowerCase();
    const phoneLogin = isPilotPhoneEmail(rawEmail) || meta.login_method === "phone_pin";
    const email = phoneLogin ? "" : rawEmail;
    const phone = profile?.phone || meta.phone || authUser.phone || "";
    const provider: UserProfile["authProvider"] = phoneLogin || authUser.phone ? "phone" : authUser.app_metadata?.provider === "google" ? "google" : "email";
    const displayName = (profile?.display_name || meta.full_name || meta.name || (email ? email.split("@")[0] : "") || (phone ? `Bạn ${phone.slice(-4)}` : "Vận động viên"))
      .trim().slice(0, 40);

    if (!profile) {
      const row: SynesisProfileRow = {
        id: authUser.id,
        display_name: displayName.length >= 2 ? displayName : "Vận động viên",
        email: email || null,
        phone: phone || null,
        auth_provider: provider,
        name_completed: true,
        onboarding_completed: false,
      };
      try {
        await supabase.from("synesis_profiles").upsert(row, { onConflict: "id", ignoreDuplicates: true });
      } catch (err) {
        console.warn("Không tạo được synesis_profiles:", err);
      }
      profile = row;
    }

    const stored = readStoredUser();
    const same = stored?.id === authUser.id ? stored : null;
    const mapped: UserProfile = {
      ...blankProfile({ id: authUser.id, name: displayName, email, phone, authProvider: provider, avatar: meta.avatar_url || meta.picture || "" }),
      ...(same ? { sportsProfile: same.sportsProfile, permissions: same.permissions, connectedApps: same.connectedApps, biometricEnabled: same.biometricEnabled, securityPinEnabled: same.securityPinEnabled, securityPin: same.securityPin, trustScore: same.trustScore, tier: same.tier } : {}),
      isSurveyCompleted: Boolean(profile.onboarding_completed),
    };
    saveUser(mapped);
    return mapped;
  }, [saveUser]);

  React.useEffect(() => {
    if (!isSupabaseConfigured()) {
      // Chạy trên máy: dùng phiên đã lưu; chỉ tự vào tài khoản mẫu khi bật NEXT_PUBLIC_DEMO_AUTOLOGIN
      const stored = typeof window !== "undefined" ? readStoredUser() : null;
      const loggedOut = typeof window !== "undefined" && window.localStorage.getItem(LOGGED_OUT_KEY) === "true";
      if (stored) setUser(stored);
      else if (demoAutologin() && !loggedOut) saveUser(DEMO_USER);
      setIsLoading(false);
      return;
    }
    const supabase = getSupabaseBrowserClient();
    let active = true;
    const load = async (authUser: import("@supabase/supabase-js").User | null) => {
      if (!active) return;
      if (!authUser) {
        // Không có phiên Supabase = chưa đăng nhập. Không dùng hồ sơ cũ lưu trên máy.
        setUser(null);
        try { window.localStorage.removeItem(STORAGE_KEY); } catch { /* bỏ qua */ }
        setIsLoading(false);
        return;
      }
      try {
        await userFromAuth(authUser);
      } catch (error) {
        console.error("Không tải được hồ sơ:", error);
        setUser(null);
      } finally {
        if (active) setIsLoading(false);
      }
    };
    void supabase.auth.getSession().then(({ data, error }) => {
      if (error) console.error("Không tải được phiên đăng nhập:", error);
      return load(data.session?.user ?? null);
    });
    const { data: listener } = supabase.auth.onAuthStateChange((event, session) => {
      if (event === "INITIAL_SESSION" || event === "TOKEN_REFRESHED") return;
      void load(session?.user ?? null);
    });
    return () => { active = false; listener.subscription.unsubscribe(); };
  }, [userFromAuth, saveUser]);

  const signUpWithPhone: AuthContextType["signUpWithPhone"] = async ({ phone, pin, name }) => {
    const local = normalizeVnPhone(phone);
    const email = pilotPhoneEmail(phone);
    const cleanName = name.trim().slice(0, 40);
    if (!local || !email) throw new Error("Số điện thoại chưa đúng (10 số, đầu 03/05/07/08/09).");
    if (!isValidPin(pin)) throw new Error("Mã PIN gồm 6 chữ số và không quá dễ đoán.");
    if (cleanName.length < 2) throw new Error("Tên hiển thị cần ít nhất 2 ký tự.");

    if (!isSupabaseConfigured()) {
      const accounts = readLocalAccounts();
      if (accounts[local]) throw new Error(signUpErrorVi("already registered"));
      const id = `usr_local_${local}`;
      accounts[local] = { id, name: cleanName, pin, onboarded: false };
      writeLocalAccounts(accounts);
      saveUser(blankProfile({ id, name: cleanName, email: "", phone: local, authProvider: "phone" }));
      return;
    }
    if (!(await canSignUpWithoutEmailConfirm())) {
      throw new Error("Máy chủ chưa mở đăng ký bằng số điện thoại (quản trị viên cần tắt “Confirm email” trong Supabase). Bạn có thể dùng Google trong lúc chờ.");
    }
    const supabase = getSupabaseBrowserClient();
    const { data, error } = await supabase.auth.signUp({
      email,
      password: pin,
      options: { data: { full_name: cleanName, phone: local, login_method: "phone_pin" } },
    });
    if (error) throw new Error(signUpErrorVi(error.message));
    // Supabase trả user giả (identities rỗng) khi email đã tồn tại và đang bật xác nhận email
    if (data.user && Array.isArray(data.user.identities) && data.user.identities.length === 0) {
      throw new Error(signUpErrorVi("already registered"));
    }
    if (!data.session || !data.user) throw new Error(signUpErrorVi("email not confirmed"));
    const { error: profileError } = await supabase.from("synesis_profiles").upsert({
      id: data.user.id,
      display_name: cleanName,
      email: null,
      phone: local,
      auth_provider: "phone",
      name_completed: true,
      onboarding_completed: false,
      updated_at: new Date().toISOString(),
    });
    if (profileError) throw new Error(signUpErrorVi(profileError.message));
    await userFromAuth(data.user);
  };

  const signInWithPhone: AuthContextType["signInWithPhone"] = async (phone, pin) => {
    const local = normalizeVnPhone(phone);
    const email = pilotPhoneEmail(phone);
    if (!local || !email) throw new Error("Số điện thoại chưa đúng (10 số, đầu 03/05/07/08/09).");
    if (!/^\d{6}$/.test(pin)) throw new Error("Mã PIN gồm đúng 6 chữ số.");

    if (!isSupabaseConfigured()) {
      const acc = readLocalAccounts()[local];
      if (!acc || acc.pin !== pin) throw new Error(signUpErrorVi("invalid login credentials"));
      const stored = readStoredUser();
      const u = stored?.id === acc.id ? stored : blankProfile({ id: acc.id, name: acc.name, email: "", phone: local, authProvider: "phone" });
      const completed = { ...u, isSurveyCompleted: u.isSurveyCompleted || acc.onboarded };
      saveUser(completed);
      return { needsOnboarding: !completed.isSurveyCompleted };
    }
    const supabase = getSupabaseBrowserClient();
    const { data, error } = await supabase.auth.signInWithPassword({ email, password: pin });
    if (error) throw new Error(signUpErrorVi(error.message));
    const u = await userFromAuth(data.user);
    return { needsOnboarding: !u.isSurveyCompleted };
  };

  const loginWithGoogle = async () => {
    if (!isSupabaseConfigured()) {
      throw new Error("Đăng nhập Google cần máy chủ Supabase. Bản chạy trên máy hãy dùng số điện thoại.");
    }
    const { error } = await getSupabaseBrowserClient().auth.signInWithOAuth({
      provider: "google",
      options: { redirectTo: `${window.location.origin}/auth/callback`, queryParams: { prompt: "select_account" } },
    });
    if (error) throw new Error(`Không mở được đăng nhập Google: ${error.message}`);
  };

  const logout = () => {
    if (isSupabaseConfigured()) void getSupabaseBrowserClient().auth.signOut();
    saveUser(null);
  };

  const updateSurvey = (profileData: Partial<UserSportsProfile>) => {
    if (!user) return;
    saveUser({ ...user, isSurveyCompleted: true, sportsProfile: { ...user.sportsProfile, ...profileData } });
  };

  const updateProfile = (data: Partial<UserProfile>) => {
    if (!user) return;
    saveUser({ ...user, ...data, sportsProfile: { ...user.sportsProfile, ...(data.sportsProfile || {}) } });
  };

  const completeOnboarding: AuthContextType["completeOnboarding"] = (data) => {
    if (!user) return;
    const displayName = (data.name || user.name).trim().slice(0, 40);
    const completedUser: UserProfile = {
      ...user,
      name: displayName,
      isSurveyCompleted: true,
      sportsProfile: { ...user.sportsProfile, ...data.sportsProfile },
      permissions: { ...user.permissions, ...data.permissions },
      connectedApps: { ...user.connectedApps, ...data.connectedApps },
    };
    saveUser(completedUser);
    if (!isSupabaseConfigured()) {
      const accounts = readLocalAccounts();
      const found = Object.entries(accounts).find(([, a]) => a.id === user.id);
      if (found) { accounts[found[0]] = { ...found[1], name: displayName, onboarded: true }; writeLocalAccounts(accounts); }
      return;
    }
    void getSupabaseBrowserClient().from("synesis_profiles").update({
      display_name: displayName.length >= 2 ? displayName : user.name,
      onboarding_completed: true,
      updated_at: new Date().toISOString(),
    }).eq("id", user.id).then(({ error }) => {
      if (error) console.error("Không lưu được trạng thái onboarding:", error);
    });
  };

  const updatePermissions = (perms: Partial<UserPermissions>) => {
    if (!user) return;
    saveUser({ ...user, permissions: { ...user.permissions, ...perms } });
  };

  const toggleAppConnection = (app: keyof ConnectedApps, state?: boolean) => {
    if (!user) return;
    const current = user.connectedApps?.[app] ?? false;
    saveUser({ ...user, connectedApps: { ...user.connectedApps, [app]: state !== undefined ? state : !current } });
  };

  const toggleBiometric = () => {
    if (!user) return;
    saveUser({ ...user, biometricEnabled: !user.biometricEnabled });
  };

  const togglePrivacyZone = () => {
    if (!user) return;
    saveUser({ ...user, sportsProfile: { ...user.sportsProfile, privacyZoneEnabled: !user.sportsProfile.privacyZoneEnabled } });
  };

  const setSecurityPin = (pin: string) => {
    if (!user) return;
    saveUser({ ...user, securityPinEnabled: !!pin, securityPin: pin });
  };

  return (
    <AuthContext.Provider
      value={{
        user,
        isAuthenticated: !!user,
        isLoading,
        signInWithPhone,
        signUpWithPhone,
        loginWithGoogle,
        logout,
        updateSurvey,
        updateProfile,
        completeOnboarding,
        updatePermissions,
        toggleAppConnection,
        toggleBiometric,
        togglePrivacyZone,
        setSecurityPin,
      }}
    >
      {children}
    </AuthContext.Provider>
  );
}

export function useAuth() {
  const context = React.useContext(AuthContext);
  if (!context) {
    throw new Error("useAuth must be used within an AuthProvider");
  }
  return context;
}
