-- Nâng giới hạn tài khoản đợt thử nghiệm SYNESIS từ 10 lên 50 (nhóm + bạn bè + ban giám khảo).
-- Chỉ đổi con số giới hạn; logic khoá tuần tự và giữ chỗ giữ nguyên như hai migration 20261114.

create or replace function public.enforce_synesis_profile_limit()
returns trigger
language plpgsql
security definer
set search_path = ''
as $$
declare
  current_profiles bigint;
begin
  if not exists (select 1 from public.synesis_profiles where id = new.id) then
    perform pg_catalog.pg_advisory_xact_lock(74182, 10);
    select count(*) into current_profiles from public.synesis_profiles;
    if current_profiles >= 50 then
      raise exception using errcode = 'P0001', message = 'SYNESIS_REGISTRATION_LIMIT_REACHED';
    end if;
  end if;
  return new;
end;
$$;


create or replace function public.hook_limit_synesis_signups(event jsonb)
returns jsonb
language plpgsql
security definer
set search_path = ''
as $$
declare
  new_user_id uuid;
  existing_users bigint;
  pending_signups bigint;
begin
  new_user_id := nullif(event->'user'->>'id', '')::uuid;
  if new_user_id is null then
    return jsonb_build_object(
      'error', jsonb_build_object(
        'http_code', 400,
        'message', 'SYNESIS_SIGNUP_INVALID_EVENT'
      )
    );
  end if;

  perform pg_catalog.pg_advisory_xact_lock(74182, 11);

  if exists (select 1 from auth.users where id = new_user_id) then
    return '{}'::jsonb;
  end if;

  if exists (
    select 1 from public.synesis_signup_reservations
    where user_id = new_user_id and reserved_at > pg_catalog.now() - interval '30 minutes'
  ) then
    return '{}'::jsonb;
  end if;

  delete from public.synesis_signup_reservations
  where reserved_at <= pg_catalog.now() - interval '30 minutes';

  select count(*) into existing_users from auth.users;
  select count(*) into pending_signups
  from public.synesis_signup_reservations as r
  where not exists (select 1 from auth.users as u where u.id = r.user_id);

  if existing_users + pending_signups >= 50 then
    return jsonb_build_object(
      'error', jsonb_build_object(
        'http_code', 429,
        'message', 'SYNESIS_DEMO_CAP_REACHED: Đợt thử nghiệm đã đủ 50 tài khoản.'
      )
    );
  end if;

  insert into public.synesis_signup_reservations (user_id, reserved_at)
  values (new_user_id, pg_catalog.now())
  on conflict (user_id) do update set reserved_at = excluded.reserved_at;

  return '{}'::jsonb;
end;
$$;


comment on function public.hook_limit_synesis_signups(jsonb) is
  'Before User Created hook: temporarily limits this project to 50 Auth users. Disable after the SYNESIS pilot.';
