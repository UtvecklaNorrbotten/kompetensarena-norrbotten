-- Läsbehörighet till de skyddade tabellerna krävs. Visar bara sammanställningar.
with restored as (
select d.observed, count(i.post_id) as n, count(distinct i.post_id) as unique_ids,
 jsonb_object_agg(i.post_id,i.payload) filter(where i.post_id is not null) as reconstructed
from public.av_postings d left join public.av_posting_intervals i on i.valid_from<=d.observed and (i.valid_to>d.observed or i.valid_to is null)
group by d.observed)
select d.observed,r.n,r.n=r.unique_ids as no_overlap, r.reconstructed=d.records as exact_match, c.verified,c.live from public.av_postings d join restored r using(observed) left join public.av_posting_checks c using(observed) order by observed;
