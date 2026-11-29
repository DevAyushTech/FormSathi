create table if not exists public.scheme_sources (
  id uuid primary key default gen_random_uuid(),
  title text not null,
  description text not null,
  official_url text not null unique,
  source_type text not null default 'official_portal',
  categories text[] not null default '{}',
  keywords text[] not null default '{}',
  jurisdiction text not null default 'India',
  source_owner text not null,
  verified_at date not null,
  is_active boolean not null default true,
  created_at timestamptz not null default now()
);
alter table public.scheme_sources enable row level security;
drop policy if exists "public can read active official sources" on public.scheme_sources;
create policy "public can read active official sources" on public.scheme_sources
for select to anon, authenticated using (is_active=true);
insert into public.scheme_sources(title,description,official_url,source_owner,categories,keywords,verified_at)
values
('myScheme — Government scheme discovery','Official national discovery portal for Central and State/UT government schemes. Use its personalised search and scheme pages to confirm eligibility, documents, benefits and application links.','https://www.myscheme.gov.in/','Digital India / Government of India',array['discovery','all categories'],array['scheme','eligibility','benefits','search','central','state','union territory'],current_date),
('National Portal of India — Government schemes','Official government directory for schemes and public information across ministries and categories.','https://www.india.gov.in/my-government/schemes','Government of India',array['discovery','all categories'],array['government','scheme','directory','ministry','central'],current_date),
('National Scholarship Portal','Official portal for scholarship information and application workflows. Confirm the current scheme, dates and requirements on the portal.','https://scholarships.gov.in/','Government of India',array['education','scholarship'],array['student','scholarship','education','school','college','university','fee','financial aid'],current_date),
('PM-KISAN official portal','Official portal for PM-KISAN beneficiary and scheme information. Confirm current rules and status through the official portal.','https://pmkisan.gov.in/','Ministry of Agriculture and Farmers Welfare',array['agriculture','farmers'],array['farmer','agriculture','kisan','income support','pm kisan'],current_date),
('Ayushman Bharat PM-JAY','Official portal for Ayushman Bharat Pradhan Mantri Jan Arogya Yojana information and beneficiary services.','https://pmjay.gov.in/','National Health Authority',array['health'],array['health','hospital','medical','ayushman','pmjay','health insurance'],current_date),
('e-Shram','Official portal for registration and social-security information for unorganised workers.','https://eshram.gov.in/','Ministry of Labour and Employment',array['employment','social security'],array['worker','unorganised','labour','employment','social security','eshram'],current_date),
('PMAY-Gramin','Official portal for rural housing scheme information.','https://pmayg.nic.in/','Ministry of Rural Development',array['housing','rural'],array['house','housing','rural','pmay','awas'],current_date),
('PMAY-Urban','Official portal for urban housing scheme information.','https://pmay-urban.gov.in/','Ministry of Housing and Urban Affairs',array['housing','urban'],array['house','housing','urban','pmay','awas'],current_date),
('National Career Service','Government portal for jobs, career services, counselling and employment information.','https://www.ncs.gov.in/','Ministry of Labour and Employment',array['employment','skills'],array['job','jobs','employment','career','skill','training','work'],current_date),
('MGNREGA / NREGS','Official portal for rural employment programme information and services.','https://nrega.dord.gov.in/','Ministry of Rural Development',array['employment','rural'],array['rural','employment','work','wage','job guarantee','mgnrega','nrega'],current_date),
('Pradhan Mantri Ujjwala Yojana','Official portal for PMUY information and LPG connection-related guidance.','https://www.pmuy.gov.in/','Ministry of Petroleum and Natural Gas',array['energy','women'],array['gas','lpg','ujjwala','women','household'],current_date)
on conflict(official_url) do update set title=excluded.title,description=excluded.description,source_owner=excluded.source_owner,categories=excluded.categories,keywords=excluded.keywords,verified_at=excluded.verified_at,is_active=true;
