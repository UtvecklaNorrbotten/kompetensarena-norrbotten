export type Json =
  | string
  | number
  | boolean
  | null
  | { [key: string]: Json | undefined }
  | Json[]

export type Database = {
  // Allows to automatically instantiate createClient with right options
  // instead of createClient<Database, { PostgrestVersion: 'XX' }>(URL, KEY)
  __InternalSupabase: {
    PostgrestVersion: "14.17"
  }
  public: {
    Tables: {
      af_revision_fingerprints: {
        Row: {
          checked_at: string
          checksum: string
          period: string
          row_count: number
          source_manifest: NonNullable<Json>
          source_release_period: string | null
          target: string
        }
        ComputedFields: never
        Insert: {
          checked_at?: string
          checksum: string
          period: string
          row_count: number
          source_manifest?: NonNullable<Json>
          source_release_period?: string | null
          target: string
        }
        Update: {
          checked_at?: string
          checksum?: string
          period?: string
          row_count?: number
          source_manifest?: NonNullable<Json>
          source_release_period?: string | null
          target?: string
        }
        Relationships: []
      }
      afr_ae_current: {
        Row: {
          ae_stat: number | null
          ae_typ: number | null
          anst_kl: number | null
          cfar_nr: number
          current_history_id: number | null
          first_seen_at: string
          hj_verks_je: number | null
          in_source: boolean
          je_id: string | null
          kommun: string | null
          lan: string | null
          nord_sw: number | null
          ost_sw: number | null
          primary_sni: string | null
          removed_observed_at: string | null
          row_hash: string
          slut_dat: string | null
          start_dat: string | null
          sync_id: string
          tat_ort_sma_ort_ben: string | null
          tat_ort_sma_ort_kod: string | null
          tat_sma_typ_kod: string | null
        }
        ComputedFields: never
        Insert: {
          ae_stat?: number | null
          ae_typ?: number | null
          anst_kl?: number | null
          cfar_nr: number
          current_history_id?: number | null
          first_seen_at?: string
          hj_verks_je?: number | null
          in_source?: boolean
          je_id?: string | null
          kommun?: string | null
          lan?: string | null
          nord_sw?: number | null
          ost_sw?: number | null
          primary_sni?: string | null
          removed_observed_at?: string | null
          row_hash: string
          slut_dat?: string | null
          start_dat?: string | null
          sync_id: string
          tat_ort_sma_ort_ben?: string | null
          tat_ort_sma_ort_kod?: string | null
          tat_sma_typ_kod?: string | null
        }
        Update: {
          ae_stat?: number | null
          ae_typ?: number | null
          anst_kl?: number | null
          cfar_nr?: number
          current_history_id?: number | null
          first_seen_at?: string
          hj_verks_je?: number | null
          in_source?: boolean
          je_id?: string | null
          kommun?: string | null
          lan?: string | null
          nord_sw?: number | null
          ost_sw?: number | null
          primary_sni?: string | null
          removed_observed_at?: string | null
          row_hash?: string
          slut_dat?: string | null
          start_dat?: string | null
          sync_id?: string
          tat_ort_sma_ort_ben?: string | null
          tat_ort_sma_ort_kod?: string | null
          tat_sma_typ_kod?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "afr_ae_current_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
          {
            foreignKeyName: "afr_ae_current_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_ae_history: {
        Row: {
          ae_stat: number | null
          ae_typ: number | null
          anst_kl: number | null
          cfar_nr: number
          change_types: string[]
          history_id: number
          hj_verks_je: number | null
          in_source: boolean
          je_id: string | null
          kommun: string | null
          lan: string | null
          nord_sw: number | null
          ost_sw: number | null
          row_hash: string
          slut_dat: string | null
          sni: Json | null
          start_dat: string | null
          sync_id: string
          tat_ort_sma_ort_ben: string | null
          tat_ort_sma_ort_kod: string | null
          tat_sma_typ_kod: string | null
          valid_from: string
          valid_to: string | null
        }
        ComputedFields: never
        Insert: {
          ae_stat?: number | null
          ae_typ?: number | null
          anst_kl?: number | null
          cfar_nr: number
          change_types: string[]
          history_id?: never
          hj_verks_je?: number | null
          in_source?: boolean
          je_id?: string | null
          kommun?: string | null
          lan?: string | null
          nord_sw?: number | null
          ost_sw?: number | null
          row_hash: string
          slut_dat?: string | null
          sni?: Json | null
          start_dat?: string | null
          sync_id: string
          tat_ort_sma_ort_ben?: string | null
          tat_ort_sma_ort_kod?: string | null
          tat_sma_typ_kod?: string | null
          valid_from: string
          valid_to?: string | null
        }
        Update: {
          ae_stat?: number | null
          ae_typ?: number | null
          anst_kl?: number | null
          cfar_nr?: number
          change_types?: string[]
          history_id?: never
          hj_verks_je?: number | null
          in_source?: boolean
          je_id?: string | null
          kommun?: string | null
          lan?: string | null
          nord_sw?: number | null
          ost_sw?: number | null
          row_hash?: string
          slut_dat?: string | null
          sni?: Json | null
          start_dat?: string | null
          sync_id?: string
          tat_ort_sma_ort_ben?: string | null
          tat_ort_sma_ort_kod?: string | null
          tat_sma_typ_kod?: string | null
          valid_from?: string
          valid_to?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "afr_ae_history_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
          {
            foreignKeyName: "afr_ae_history_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_ae_sni_current: {
        Row: {
          andel_procent: number | null
          avdelnings_kod: string | null
          cfar_nr: number
          naringsgren: string
          rangordning: number
        }
        ComputedFields: never
        Insert: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          cfar_nr: number
          naringsgren: string
          rangordning: number
        }
        Update: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          cfar_nr?: number
          naringsgren?: string
          rangordning?: number
        }
        Relationships: [
          {
            foreignKeyName: "afr_ae_sni_current_cfar_nr_fkey"
            columns: ["cfar_nr"]
            isOneToOne: false
            referencedRelation: "afr_ae_analysis"
            referencedColumns: ["cfar_nr"]
          },
          {
            foreignKeyName: "afr_ae_sni_current_cfar_nr_fkey"
            columns: ["cfar_nr"]
            isOneToOne: false
            referencedRelation: "afr_ae_current"
            referencedColumns: ["cfar_nr"]
          },
        ]
      }
      afr_ae_sni_history: {
        Row: {
          andel_procent: number | null
          avdelnings_kod: string | null
          history_id: number
          naringsgren: string
          rangordning: number
        }
        ComputedFields: never
        Insert: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          history_id: number
          naringsgren: string
          rangordning: number
        }
        Update: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          history_id?: number
          naringsgren?: string
          rangordning?: number
        }
        Relationships: [
          {
            foreignKeyName: "afr_ae_sni_history_history_id_fkey"
            columns: ["history_id"]
            isOneToOne: false
            referencedRelation: "afr_ae_history"
            referencedColumns: ["history_id"]
          },
        ]
      }
      afr_agkat_group: {
        Row: {
          ag_kat: string
          grupp: string
        }
        ComputedFields: never
        Insert: {
          ag_kat: string
          grupp: string
        }
        Update: {
          ag_kat?: string
          grupp?: string
        }
        Relationships: []
      }
      afr_code_value_history: {
        Row: {
          change: string
          id: number
          kod: string
          new_extra: Json | null
          new_klartext: string | null
          observed_at: string
          old_extra: Json | null
          old_klartext: string | null
          table_name: string
        }
        ComputedFields: never
        Insert: {
          change: string
          id?: never
          kod: string
          new_extra?: Json | null
          new_klartext?: string | null
          observed_at?: string
          old_extra?: Json | null
          old_klartext?: string | null
          table_name: string
        }
        Update: {
          change?: string
          id?: never
          kod?: string
          new_extra?: Json | null
          new_klartext?: string | null
          observed_at?: string
          old_extra?: Json | null
          old_klartext?: string | null
          table_name?: string
        }
        Relationships: []
      }
      afr_code_values: {
        Row: {
          active: boolean
          extra: NonNullable<Json>
          first_seen_at: string
          klartext: string | null
          kod: string
          table_name: string
          updated_at: string
        }
        ComputedFields: never
        Insert: {
          active?: boolean
          extra?: NonNullable<Json>
          first_seen_at?: string
          klartext?: string | null
          kod: string
          table_name: string
          updated_at?: string
        }
        Update: {
          active?: boolean
          extra?: NonNullable<Json>
          first_seen_at?: string
          klartext?: string | null
          kod?: string
          table_name?: string
          updated_at?: string
        }
        Relationships: []
      }
      afr_deferred_ddl: {
        Row: {
          ddl: string
          name: string
          ord: number
        }
        ComputedFields: never
        Insert: {
          ddl: string
          name: string
          ord: number
        }
        Update: {
          ddl?: string
          name?: string
          ord?: number
        }
        Relationships: []
      }
      afr_je_current: {
        Row: {
          ae_ant: number | null
          ag_kat: string | null
          anst_kl: string | null
          arb_giv_stat: string | null
          bol_stat: string | null
          current_history_id: number | null
          f_skatt_stat: string | null
          first_seen_at: string
          ftg_stat: string | null
          in_source: boolean
          je_id: string
          jurform: string | null
          kommun_sate: string | null
          lan_sate: string | null
          moms_stat: string | null
          oms_ar: number | null
          oms_kl: string | null
          primary_sni: string | null
          priv_publ: string | null
          reg_dat: string | null
          removed_observed_at: string | null
          row_hash: string
          sektor: string | null
          slut_dat: string | null
          start_dat: string | null
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          ae_ant?: number | null
          ag_kat?: string | null
          anst_kl?: string | null
          arb_giv_stat?: string | null
          bol_stat?: string | null
          current_history_id?: number | null
          f_skatt_stat?: string | null
          first_seen_at?: string
          ftg_stat?: string | null
          in_source?: boolean
          je_id: string
          jurform?: string | null
          kommun_sate?: string | null
          lan_sate?: string | null
          moms_stat?: string | null
          oms_ar?: number | null
          oms_kl?: string | null
          primary_sni?: string | null
          priv_publ?: string | null
          reg_dat?: string | null
          removed_observed_at?: string | null
          row_hash: string
          sektor?: string | null
          slut_dat?: string | null
          start_dat?: string | null
          sync_id: string
        }
        Update: {
          ae_ant?: number | null
          ag_kat?: string | null
          anst_kl?: string | null
          arb_giv_stat?: string | null
          bol_stat?: string | null
          current_history_id?: number | null
          f_skatt_stat?: string | null
          first_seen_at?: string
          ftg_stat?: string | null
          in_source?: boolean
          je_id?: string
          jurform?: string | null
          kommun_sate?: string | null
          lan_sate?: string | null
          moms_stat?: string | null
          oms_ar?: number | null
          oms_kl?: string | null
          primary_sni?: string | null
          priv_publ?: string | null
          reg_dat?: string | null
          removed_observed_at?: string | null
          row_hash?: string
          sektor?: string | null
          slut_dat?: string | null
          start_dat?: string | null
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_je_current_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: true
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
          {
            foreignKeyName: "afr_je_current_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_je_history: {
        Row: {
          ae_ant: number | null
          ag_kat: string | null
          anst_kl: string | null
          arb_giv_stat: string | null
          bol_stat: string | null
          change_types: string[]
          f_skatt_stat: string | null
          ftg_stat: string | null
          history_id: number
          in_source: boolean
          je_id: string
          jurform: string | null
          kommun_sate: string | null
          lan_sate: string | null
          moms_stat: string | null
          oms_ar: number | null
          oms_kl: string | null
          priv_publ: string | null
          reg_dat: string | null
          row_hash: string
          sektor: string | null
          slut_dat: string | null
          sni: Json | null
          start_dat: string | null
          sync_id: string
          valid_from: string
          valid_to: string | null
        }
        ComputedFields: never
        Insert: {
          ae_ant?: number | null
          ag_kat?: string | null
          anst_kl?: string | null
          arb_giv_stat?: string | null
          bol_stat?: string | null
          change_types: string[]
          f_skatt_stat?: string | null
          ftg_stat?: string | null
          history_id?: never
          in_source?: boolean
          je_id: string
          jurform?: string | null
          kommun_sate?: string | null
          lan_sate?: string | null
          moms_stat?: string | null
          oms_ar?: number | null
          oms_kl?: string | null
          priv_publ?: string | null
          reg_dat?: string | null
          row_hash: string
          sektor?: string | null
          slut_dat?: string | null
          sni?: Json | null
          start_dat?: string | null
          sync_id: string
          valid_from: string
          valid_to?: string | null
        }
        Update: {
          ae_ant?: number | null
          ag_kat?: string | null
          anst_kl?: string | null
          arb_giv_stat?: string | null
          bol_stat?: string | null
          change_types?: string[]
          f_skatt_stat?: string | null
          ftg_stat?: string | null
          history_id?: never
          in_source?: boolean
          je_id?: string
          jurform?: string | null
          kommun_sate?: string | null
          lan_sate?: string | null
          moms_stat?: string | null
          oms_ar?: number | null
          oms_kl?: string | null
          priv_publ?: string | null
          reg_dat?: string | null
          row_hash?: string
          sektor?: string | null
          slut_dat?: string | null
          sni?: Json | null
          start_dat?: string | null
          sync_id?: string
          valid_from?: string
          valid_to?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "afr_je_history_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
          {
            foreignKeyName: "afr_je_history_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_je_ident: {
        Row: {
          first_seen_at: string
          je_id: string
          org_nr: string | null
          pe_org_nr: string
        }
        ComputedFields: never
        Insert: {
          first_seen_at?: string
          je_id?: string
          org_nr?: string | null
          pe_org_nr: string
        }
        Update: {
          first_seen_at?: string
          je_id?: string
          org_nr?: string | null
          pe_org_nr?: string
        }
        Relationships: []
      }
      afr_je_sni_current: {
        Row: {
          andel_procent: number | null
          avdelnings_kod: string | null
          je_id: string
          naringsgren: string
          rangordning: number
        }
        ComputedFields: never
        Insert: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          je_id: string
          naringsgren: string
          rangordning: number
        }
        Update: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          je_id?: string
          naringsgren?: string
          rangordning?: number
        }
        Relationships: [
          {
            foreignKeyName: "afr_je_sni_current_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_current"
            referencedColumns: ["je_id"]
          },
        ]
      }
      afr_je_sni_history: {
        Row: {
          andel_procent: number | null
          avdelnings_kod: string | null
          history_id: number
          naringsgren: string
          rangordning: number
        }
        ComputedFields: never
        Insert: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          history_id: number
          naringsgren: string
          rangordning: number
        }
        Update: {
          andel_procent?: number | null
          avdelnings_kod?: string | null
          history_id?: number
          naringsgren?: string
          rangordning?: number
        }
        Relationships: [
          {
            foreignKeyName: "afr_je_sni_history_history_id_fkey"
            columns: ["history_id"]
            isOneToOne: false
            referencedRelation: "afr_je_history"
            referencedColumns: ["history_id"]
          },
        ]
      }
      afr_profile_current: {
        Row: {
          contact: NonNullable<Json>
          contact_hash: string
          entity: string
          entity_id: string
          observed_at: string
          payload_hash: string
          source_date: string
          version_id: number
        }
        ComputedFields: never
        Insert: {
          contact: NonNullable<Json>
          contact_hash: string
          entity: string
          entity_id: string
          observed_at: string
          payload_hash: string
          source_date: string
          version_id: number
        }
        Update: {
          contact?: NonNullable<Json>
          contact_hash?: string
          entity?: string
          entity_id?: string
          observed_at?: string
          payload_hash?: string
          source_date?: string
          version_id?: number
        }
        Relationships: [
          {
            foreignKeyName: "afr_profile_current_version_id_fkey"
            columns: ["version_id"]
            isOneToOne: false
            referencedRelation: "afr_profile_versions"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_profile_releases: {
        Row: {
          completed_at: string
          details: NonNullable<Json>
          source_date: string
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          completed_at?: string
          details: NonNullable<Json>
          source_date: string
          sync_id: string
        }
        Update: {
          completed_at?: string
          details?: NonNullable<Json>
          source_date?: string
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_profile_releases_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: true
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_profile_versions: {
        Row: {
          change_types: string[]
          entity: string
          entity_id: string
          id: number
          observed_at: string
          payload: NonNullable<Json>
          payload_hash: string
          source_date: string
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          change_types: string[]
          entity: string
          entity_id: string
          id?: never
          observed_at: string
          payload: NonNullable<Json>
          payload_hash: string
          source_date: string
          sync_id: string
        }
        Update: {
          change_types?: string[]
          entity?: string
          entity_id?: string
          id?: never
          observed_at?: string
          payload?: NonNullable<Json>
          payload_hash?: string
          source_date?: string
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_profile_versions_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_stage_records: {
        Row: {
          entity: string
          key: string
          op: string
          payload: Json | null
          row_hash: string | null
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          entity: string
          key: string
          op: string
          payload?: Json | null
          row_hash?: string | null
          sync_id: string
        }
        Update: {
          entity?: string
          key?: string
          op?: string
          payload?: Json | null
          row_hash?: string | null
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_stage_records_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_sync_chunks: {
        Row: {
          checksum: string
          chunk_index: number
          created_at: string
          entity: string
          removed_count: number
          row_count: number
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          checksum: string
          chunk_index: number
          created_at?: string
          entity: string
          removed_count?: number
          row_count: number
          sync_id: string
        }
        Update: {
          checksum?: string
          chunk_index?: number
          created_at?: string
          entity?: string
          removed_count?: number
          row_count?: number
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_sync_chunks_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      afr_syncs: {
        Row: {
          ae_source_count: number
          api_version: string | null
          confirm_large_removal: boolean
          created_at: string
          error_message: string | null
          expected_ae_chunks: number
          expected_je_chunks: number
          fetched_at: string
          finalized_at: string | null
          id: string
          je_source_count: number
          last_activity_at: string
          mode: string
          received_ae_chunks: number
          received_je_chunks: number
          run_id: string | null
          source_date: string
          stats: NonNullable<Json>
          status: string
        }
        ComputedFields: never
        Insert: {
          ae_source_count: number
          api_version?: string | null
          confirm_large_removal?: boolean
          created_at?: string
          error_message?: string | null
          expected_ae_chunks: number
          expected_je_chunks: number
          fetched_at: string
          finalized_at?: string | null
          id?: string
          je_source_count: number
          last_activity_at?: string
          mode: string
          received_ae_chunks?: number
          received_je_chunks?: number
          run_id?: string | null
          source_date: string
          stats?: NonNullable<Json>
          status?: string
        }
        Update: {
          ae_source_count?: number
          api_version?: string | null
          confirm_large_removal?: boolean
          created_at?: string
          error_message?: string | null
          expected_ae_chunks?: number
          expected_je_chunks?: number
          fetched_at?: string
          finalized_at?: string | null
          id?: string
          je_source_count?: number
          last_activity_at?: string
          mode?: string
          received_ae_chunks?: number
          received_je_chunks?: number
          run_id?: string | null
          source_date?: string
          stats?: NonNullable<Json>
          status?: string
        }
        Relationships: [
          {
            foreignKeyName: "afr_syncs_run_id_fkey"
            columns: ["run_id"]
            isOneToOne: false
            referencedRelation: "data_source_runs"
            referencedColumns: ["id"]
          },
        ]
      }
      agg_af_duration: {
        Row: {
          dimension_type: string
          dimension_value: string
          geo_code: string
          lower12: boolean
          lower24: boolean
          lower6: boolean
          over12: number | null
          over24: number | null
          over6: number | null
          period: string
          total: number | null
        }
        ComputedFields: never
        Insert: {
          dimension_type: string
          dimension_value: string
          geo_code: string
          lower12?: boolean
          lower24?: boolean
          lower6?: boolean
          over12?: number | null
          over24?: number | null
          over6?: number | null
          period: string
          total?: number | null
        }
        Update: {
          dimension_type?: string
          dimension_value?: string
          geo_code?: string
          lower12?: boolean
          lower24?: boolean
          lower6?: boolean
          over12?: number | null
          over24?: number | null
          over6?: number | null
          period?: string
          total?: number | null
        }
        Relationships: [
          {
            foreignKeyName: "agg_af_duration_geo_code_fkey"
            columns: ["geo_code"]
            isOneToOne: false
            referencedRelation: "geographies"
            referencedColumns: ["code"]
          },
        ]
      }
      agg_af_totals: {
        Row: {
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          indicator_id: string
          measure_code: string
          measure_label: string | null
          period: string
          sex: string
          value: number | null
        }
        ComputedFields: never
        Insert: {
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          indicator_id: string
          measure_code: string
          measure_label?: string | null
          period: string
          sex?: string
          value?: number | null
        }
        Update: {
          geo_code?: string
          geo_level?: Database["public"]["Enums"]["geo_level"]
          indicator_id?: string
          measure_code?: string
          measure_label?: string | null
          period?: string
          sex?: string
          value?: number | null
        }
        Relationships: [
          {
            foreignKeyName: "agg_af_totals_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      agg_af_yrkesbarometer: {
        Row: {
          delvis_helt: string | null
          geo_code: string
          hogsta_bedomningsniva: string | null
          jobbmojligheter: string | null
          original: NonNullable<Json>
          period: string
          prognos: string | null
          refreshed_at: string
          rekryteringssituation: string | null
          source_batch_id: string
          ssyk: Json | null
          yb_concept_id: string
          yrke: string | null
        }
        ComputedFields: never
        Insert: {
          delvis_helt?: string | null
          geo_code: string
          hogsta_bedomningsniva?: string | null
          jobbmojligheter?: string | null
          original: NonNullable<Json>
          period: string
          prognos?: string | null
          refreshed_at?: string
          rekryteringssituation?: string | null
          source_batch_id: string
          ssyk?: Json | null
          yb_concept_id: string
          yrke?: string | null
        }
        Update: {
          delvis_helt?: string | null
          geo_code?: string
          hogsta_bedomningsniva?: string | null
          jobbmojligheter?: string | null
          original?: NonNullable<Json>
          period?: string
          prognos?: string | null
          refreshed_at?: string
          rekryteringssituation?: string | null
          source_batch_id?: string
          ssyk?: Json | null
          yb_concept_id?: string
          yrke?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "agg_af_yrkesbarometer_geo_code_fkey"
            columns: ["geo_code"]
            isOneToOne: false
            referencedRelation: "geographies"
            referencedColumns: ["code"]
          },
        ]
      }
      agg_afr_ae_dynamics: {
        Row: {
          ended: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          month: string
          started: number
        }
        ComputedFields: never
        Insert: {
          ended?: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          month: string
          started?: number
        }
        Update: {
          ended?: number
          geo_code?: string
          geo_level?: Database["public"]["Enums"]["geo_level"]
          month?: string
          started?: number
        }
        Relationships: []
      }
      agg_afr_ae_structure: {
        Row: {
          anst_kl: number
          arbetsstallen: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          sni_avdelning: string
          sni2: string
        }
        ComputedFields: never
        Insert: {
          anst_kl: number
          arbetsstallen: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          sni_avdelning: string
          sni2: string
        }
        Update: {
          anst_kl?: number
          arbetsstallen?: number
          geo_code?: string
          geo_level?: Database["public"]["Enums"]["geo_level"]
          sni_avdelning?: string
          sni2?: string
        }
        Relationships: []
      }
      agg_afr_je_sector: {
        Row: {
          anst_kl: string
          enheter: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          jurform: string
          priv_publ: string
        }
        ComputedFields: never
        Insert: {
          anst_kl: string
          enheter: number
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          jurform: string
          priv_publ: string
        }
        Update: {
          anst_kl?: string
          enheter?: number
          geo_code?: string
          geo_level?: Database["public"]["Enums"]["geo_level"]
          jurform?: string
          priv_publ?: string
        }
        Relationships: []
      }
      agg_e3_matchning: {
        Row: {
          delvis: number | null
          forvarvsgrad: number | null
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          helt: number | null
          inte: number | null
          matchad_forvarvsgrad: number | null
          period: string
          saknas: number | null
          sni_code: string
          sni_label: string | null
          totalt: number | null
          utbildning_code: string
          utbildning_label: string | null
        }
        ComputedFields: never
        Insert: {
          delvis?: number | null
          forvarvsgrad?: number | null
          geo_code: string
          geo_level: Database["public"]["Enums"]["geo_level"]
          helt?: number | null
          inte?: number | null
          matchad_forvarvsgrad?: number | null
          period: string
          saknas?: number | null
          sni_code: string
          sni_label?: string | null
          totalt?: number | null
          utbildning_code: string
          utbildning_label?: string | null
        }
        Update: {
          delvis?: number | null
          forvarvsgrad?: number | null
          geo_code?: string
          geo_level?: Database["public"]["Enums"]["geo_level"]
          helt?: number | null
          inte?: number | null
          matchad_forvarvsgrad?: number | null
          period?: string
          saknas?: number | null
          sni_code?: string
          sni_label?: string | null
          totalt?: number | null
          utbildning_code?: string
          utbildning_label?: string | null
        }
        Relationships: []
      }
      agg_refresh_state: {
        Row: {
          duration_ms: number | null
          name: string
          refreshed_at: string
          row_count: number
          scope: string | null
          source_marker: string | null
        }
        ComputedFields: never
        Insert: {
          duration_ms?: number | null
          name: string
          refreshed_at?: string
          row_count?: number
          scope?: string | null
          source_marker?: string | null
        }
        Update: {
          duration_ms?: number | null
          name?: string
          refreshed_at?: string
          row_count?: number
          scope?: string | null
          source_marker?: string | null
        }
        Relationships: []
      }
      agg_uka_university: {
        Row: {
          breakdown: string
          category: string
          gender: string
          indicator_id: string
          period: string
          university: string
          value: number | null
        }
        ComputedFields: never
        Insert: {
          breakdown?: string
          category?: string
          gender?: string
          indicator_id: string
          period: string
          university: string
          value?: number | null
        }
        Update: {
          breakdown?: string
          category?: string
          gender?: string
          indicator_id?: string
          period?: string
          university?: string
          value?: number | null
        }
        Relationships: [
          {
            foreignKeyName: "agg_uka_university_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      av_posting_checks: {
        Row: {
          checked_at: string
          closed: number | null
          collected_at: string | null
          failures: number
          first_verified_at: string | null
          interval_count: number | null
          last_error: string | null
          live: boolean
          observed: string
          opened: number | null
          original_sha256: string
          purged_at: string | null
          record_count: number
          runs: number
          verified: boolean
        }
        ComputedFields: never
        Insert: {
          checked_at?: string
          closed?: number | null
          collected_at?: string | null
          failures?: number
          first_verified_at?: string | null
          interval_count?: number | null
          last_error?: string | null
          live: boolean
          observed: string
          opened?: number | null
          original_sha256: string
          purged_at?: string | null
          record_count: number
          runs?: number
          verified: boolean
        }
        Update: {
          checked_at?: string
          closed?: number | null
          collected_at?: string | null
          failures?: number
          first_verified_at?: string | null
          interval_count?: number | null
          last_error?: string | null
          live?: boolean
          observed?: string
          opened?: number | null
          original_sha256?: string
          purged_at?: string | null
          record_count?: number
          runs?: number
          verified?: boolean
        }
        Relationships: []
      }
      av_posting_intervals: {
        Row: {
          id: number
          payload: NonNullable<Json>
          post_id: string
          valid_from: string
          valid_to: string | null
        }
        ComputedFields: never
        Insert: {
          id?: never
          payload: NonNullable<Json>
          post_id: string
          valid_from: string
          valid_to?: string | null
        }
        Update: {
          id?: never
          payload?: NonNullable<Json>
          post_id?: string
          valid_from?: string
          valid_to?: string | null
        }
        Relationships: []
      }
      av_postings: {
        Row: {
          collected_at: string
          observed: string
          records: NonNullable<Json>
        }
        ComputedFields: never
        Insert: {
          collected_at?: string
          observed: string
          records: NonNullable<Json>
        }
        Update: {
          collected_at?: string
          observed?: string
          records?: NonNullable<Json>
        }
        Relationships: []
      }
      company_account_allocations: {
        Row: {
          account_id: number
          cfar_nr: number
          estimated_net_sales: number | null
          flags: string[]
          is_estimate: boolean
          rule_version: string
          structure_basis: string
          structure_history_id: number | null
          structure_sync_id: string
          weight: number
        }
        ComputedFields: never
        Insert: {
          account_id: number
          cfar_nr: number
          estimated_net_sales?: number | null
          flags: string[]
          is_estimate?: boolean
          rule_version?: string
          structure_basis: string
          structure_history_id?: number | null
          structure_sync_id: string
          weight: number
        }
        Update: {
          account_id?: number
          cfar_nr?: number
          estimated_net_sales?: number | null
          flags?: string[]
          is_estimate?: boolean
          rule_version?: string
          structure_basis?: string
          structure_history_id?: number | null
          structure_sync_id?: string
          weight?: number
        }
        Relationships: [
          {
            foreignKeyName: "company_account_allocations_account_id_fkey"
            columns: ["account_id"]
            isOneToOne: false
            referencedRelation: "company_accounts"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "company_account_allocations_structure_history_id_fkey"
            columns: ["structure_history_id"]
            isOneToOne: false
            referencedRelation: "afr_ae_history"
            referencedColumns: ["history_id"]
          },
          {
            foreignKeyName: "company_account_allocations_structure_sync_id_fkey"
            columns: ["structure_sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      company_account_api_checks: {
        Row: {
          checked_at: string
          documents_count: number
          je_id: string
          outcome: string
          retry_after: string
        }
        ComputedFields: never
        Insert: {
          checked_at?: string
          documents_count: number
          je_id: string
          outcome: string
          retry_after: string
        }
        Update: {
          checked_at?: string
          documents_count?: number
          je_id?: string
          outcome?: string
          retry_after?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_account_api_checks_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: true
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_account_archives: {
        Row: {
          archive_key: string
          downloaded_bytes: number
          etag: string
          members: number
          scanned_at: string
          scope_hash: string
          selected: number
          size: number
          source_modified: string
        }
        ComputedFields: never
        Insert: {
          archive_key: string
          downloaded_bytes: number
          etag: string
          members: number
          scanned_at?: string
          scope_hash: string
          selected: number
          size: number
          source_modified: string
        }
        Update: {
          archive_key?: string
          downloaded_bytes?: number
          etag?: string
          members?: number
          scanned_at?: string
          scope_hash?: string
          selected?: number
          size?: number
          source_modified?: string
        }
        Relationships: []
      }
      company_account_candidates: {
        Row: {
          alternatives: NonNullable<Json>
          archive_etag: string
          archive_key: string
          archive_size: number
          checked_at: string | null
          checked_parser_version: string | null
          error_code: string | null
          je_id: string
          member_name: string
          package_sha256: string | null
          period_end: string
          source_modified: string
          status: string
        }
        ComputedFields: never
        Insert: {
          alternatives?: NonNullable<Json>
          archive_etag: string
          archive_key: string
          archive_size: number
          checked_at?: string | null
          checked_parser_version?: string | null
          error_code?: string | null
          je_id: string
          member_name: string
          package_sha256?: string | null
          period_end: string
          source_modified: string
          status?: string
        }
        Update: {
          alternatives?: NonNullable<Json>
          archive_etag?: string
          archive_key?: string
          archive_size?: number
          checked_at?: string | null
          checked_parser_version?: string | null
          error_code?: string | null
          je_id?: string
          member_name?: string
          package_sha256?: string | null
          period_end?: string
          source_modified?: string
          status?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_account_candidates_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: true
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_account_scope_members: {
        Row: {
          je_id: string
        }
        ComputedFields: never
        Insert: {
          je_id: string
        }
        Update: {
          je_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_account_scope_members_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: true
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_account_scope_state: {
        Row: {
          refreshed_at: string
          singleton: boolean
          sync_id: string
        }
        ComputedFields: never
        Insert: {
          refreshed_at?: string
          singleton?: boolean
          sync_id: string
        }
        Update: {
          refreshed_at?: string
          singleton?: boolean
          sync_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_account_scope_state_sync_id_fkey"
            columns: ["sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
        ]
      }
      company_account_supplements: {
        Row: {
          created_at: string
          document: Json | null
          document_sha256: string | null
          je_id: string
          origin: string
          package_sha256: string
          parser_version: string
          period_end: string | null
          quality_status: string
          reason: string
          source: NonNullable<Json>
        }
        ComputedFields: never
        Insert: {
          created_at?: string
          document?: Json | null
          document_sha256?: string | null
          je_id: string
          origin: string
          package_sha256: string
          parser_version: string
          period_end?: string | null
          quality_status: string
          reason: string
          source: NonNullable<Json>
        }
        Update: {
          created_at?: string
          document?: Json | null
          document_sha256?: string | null
          je_id?: string
          origin?: string
          package_sha256?: string
          parser_version?: string
          period_end?: string | null
          quality_status?: string
          reason?: string
          source?: NonNullable<Json>
        }
        Relationships: [
          {
            foreignKeyName: "company_account_supplements_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_accounts: {
        Row: {
          allocation_sync_id: string | null
          archive_key: string
          average_employees: number | null
          currency: string
          document_id: string
          document_sha256: string
          equity: number | null
          equity_ratio: number | null
          id: number
          issues: NonNullable<Json>
          je_id: string
          member_name: string
          net_sales: number | null
          observed_at: string
          operating_margin: number | null
          operating_profit: number | null
          package_sha256: string
          parser_version: string
          period_end: string
          period_start: string
          profit_for_year: number | null
          provenance: NonNullable<Json>
          report_type: string
          scope: string
          source_modified: string
          source_reference: string
          storage_path: string
          total_assets: number | null
          unit: string
        }
        ComputedFields: never
        Insert: {
          allocation_sync_id?: string | null
          archive_key: string
          average_employees?: number | null
          currency: string
          document_id: string
          document_sha256: string
          equity?: number | null
          equity_ratio?: never
          id?: never
          issues: NonNullable<Json>
          je_id: string
          member_name: string
          net_sales?: number | null
          observed_at?: string
          operating_margin?: never
          operating_profit?: number | null
          package_sha256: string
          parser_version: string
          period_end: string
          period_start: string
          profit_for_year?: number | null
          provenance: NonNullable<Json>
          report_type: string
          scope: string
          source_modified: string
          source_reference: string
          storage_path: string
          total_assets?: number | null
          unit: string
        }
        Update: {
          allocation_sync_id?: string | null
          archive_key?: string
          average_employees?: number | null
          currency?: string
          document_id?: string
          document_sha256?: string
          equity?: number | null
          equity_ratio?: never
          id?: never
          issues?: NonNullable<Json>
          je_id?: string
          member_name?: string
          net_sales?: number | null
          observed_at?: string
          operating_margin?: never
          operating_profit?: number | null
          package_sha256?: string
          parser_version?: string
          period_end?: string
          period_start?: string
          profit_for_year?: number | null
          provenance?: NonNullable<Json>
          report_type?: string
          scope?: string
          source_modified?: string
          source_reference?: string
          storage_path?: string
          total_assets?: number | null
          unit?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_accounts_allocation_sync_id_fkey"
            columns: ["allocation_sync_id"]
            isOneToOne: false
            referencedRelation: "afr_syncs"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "company_accounts_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_accounts_latest: {
        Row: {
          account_id: number
          je_id: string
        }
        ComputedFields: never
        Insert: {
          account_id: number
          je_id: string
        }
        Update: {
          account_id?: number
          je_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_accounts_latest_account_id_fkey"
            columns: ["account_id"]
            isOneToOne: false
            referencedRelation: "company_accounts"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "company_accounts_latest_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: true
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      company_gleif_current: {
        Row: {
          checked_at: string
          je_id: string
          next_check_at: string
          payload_sha256: string
          source: NonNullable<Json>
          stage: string
        }
        ComputedFields: never
        Insert: {
          checked_at?: string
          je_id: string
          next_check_at: string
          payload_sha256: string
          source: NonNullable<Json>
          stage: string
        }
        Update: {
          checked_at?: string
          je_id?: string
          next_check_at?: string
          payload_sha256?: string
          source?: NonNullable<Json>
          stage?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_gleif_current_je_id_stage_payload_sha256_fkey"
            columns: ["je_id", "stage", "payload_sha256"]
            isOneToOne: false
            referencedRelation: "company_gleif_versions"
            referencedColumns: ["je_id", "stage", "payload_sha256"]
          },
        ]
      }
      company_gleif_versions: {
        Row: {
          first_observed_at: string
          first_source: NonNullable<Json>
          je_id: string
          payload: NonNullable<Json>
          payload_sha256: string
          stage: string
        }
        ComputedFields: never
        Insert: {
          first_observed_at?: string
          first_source: NonNullable<Json>
          je_id: string
          payload: NonNullable<Json>
          payload_sha256: string
          stage: string
        }
        Update: {
          first_observed_at?: string
          first_source?: NonNullable<Json>
          je_id?: string
          payload?: NonNullable<Json>
          payload_sha256?: string
          stage?: string
        }
        Relationships: [
          {
            foreignKeyName: "company_gleif_versions_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      data_source_runs: {
        Row: {
          details: Json | null
          error_message: string | null
          finished_at: string | null
          id: string
          indicator_id: string | null
          rows_affected: number | null
          source: string
          source_id: string | null
          source_period: string | null
          started_at: string
          status: Database["public"]["Enums"]["run_status"]
        }
        ComputedFields: never
        Insert: {
          details?: Json | null
          error_message?: string | null
          finished_at?: string | null
          id?: string
          indicator_id?: string | null
          rows_affected?: number | null
          source: string
          source_id?: string | null
          source_period?: string | null
          started_at?: string
          status: Database["public"]["Enums"]["run_status"]
        }
        Update: {
          details?: Json | null
          error_message?: string | null
          finished_at?: string | null
          id?: string
          indicator_id?: string | null
          rows_affected?: number | null
          source?: string
          source_id?: string | null
          source_period?: string | null
          started_at?: string
          status?: Database["public"]["Enums"]["run_status"]
        }
        Relationships: [
          {
            foreignKeyName: "data_source_runs_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "data_source_runs_source_id_fkey"
            columns: ["source_id"]
            isOneToOne: false
            referencedRelation: "data_sources"
            referencedColumns: ["id"]
          },
        ]
      }
      data_source_state: {
        Row: {
          details: NonNullable<Json>
          last_checked_at: string | null
          last_error: string | null
          last_status: string
          last_successful_at: string | null
          latest_available_period: string | null
          latest_successful_period: string | null
          source_id: string
          updated_at: string
        }
        ComputedFields: never
        Insert: {
          details?: NonNullable<Json>
          last_checked_at?: string | null
          last_error?: string | null
          last_status?: string
          last_successful_at?: string | null
          latest_available_period?: string | null
          latest_successful_period?: string | null
          source_id: string
          updated_at?: string
        }
        Update: {
          details?: NonNullable<Json>
          last_checked_at?: string | null
          last_error?: string | null
          last_status?: string
          last_successful_at?: string | null
          latest_available_period?: string | null
          latest_successful_period?: string | null
          source_id?: string
          updated_at?: string
        }
        Relationships: [
          {
            foreignKeyName: "data_source_state_source_id_fkey"
            columns: ["source_id"]
            isOneToOne: true
            referencedRelation: "data_sources"
            referencedColumns: ["id"]
          },
        ]
      }
      data_sources: {
        Row: {
          active: boolean
          cadence: string | null
          check_from_day_of_month: number | null
          created_at: string
          id: string
          name: string
          provider: string
          source_url: string | null
        }
        ComputedFields: never
        Insert: {
          active?: boolean
          cadence?: string | null
          check_from_day_of_month?: number | null
          created_at?: string
          id: string
          name: string
          provider: string
          source_url?: string | null
        }
        Update: {
          active?: boolean
          cadence?: string | null
          check_from_day_of_month?: number | null
          created_at?: string
          id?: string
          name?: string
          provider?: string
          source_url?: string | null
        }
        Relationships: []
      }
      documents: {
        Row: {
          created_at: string
          doc_type: string | null
          id: string
          indicator_id: string | null
          storage_path: string
          title: string
          uploaded_by: string | null
          visibility: Database["public"]["Enums"]["visibility_level"]
        }
        ComputedFields: never
        Insert: {
          created_at?: string
          doc_type?: string | null
          id?: string
          indicator_id?: string | null
          storage_path: string
          title: string
          uploaded_by?: string | null
          visibility?: Database["public"]["Enums"]["visibility_level"]
        }
        Update: {
          created_at?: string
          doc_type?: string | null
          id?: string
          indicator_id?: string | null
          storage_path?: string
          title?: string
          uploaded_by?: string | null
          visibility?: Database["public"]["Enums"]["visibility_level"]
        }
        Relationships: [
          {
            foreignKeyName: "documents_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      etl_batch_chunks: {
        Row: {
          batch_id: string
          checksum: string
          chunk_index: number
          created_at: string
          row_count: number
        }
        ComputedFields: never
        Insert: {
          batch_id: string
          checksum: string
          chunk_index: number
          created_at?: string
          row_count: number
        }
        Update: {
          batch_id?: string
          checksum?: string
          chunk_index?: number
          created_at?: string
          row_count?: number
        }
        Relationships: [
          {
            foreignKeyName: "etl_batch_chunks_batch_id_fkey"
            columns: ["batch_id"]
            isOneToOne: false
            referencedRelation: "etl_batches"
            referencedColumns: ["id"]
          },
        ]
      }
      etl_batches: {
        Row: {
          base_batch_id: string | null
          created_at: string
          error_message: string | null
          expected_chunks: number
          expected_rows: number | null
          id: string
          import_key: string | null
          indicator_id: string
          kalla_uppdaterad_datum: string | null
          last_activity_at: string
          received_chunks: number
          received_rows: number
          replace_period: string | null
          run_id: string | null
          source: string
          status: Database["public"]["Enums"]["etl_batch_status"]
        }
        ComputedFields: never
        Insert: {
          base_batch_id?: string | null
          created_at?: string
          error_message?: string | null
          expected_chunks: number
          expected_rows?: number | null
          id?: string
          import_key?: string | null
          indicator_id: string
          kalla_uppdaterad_datum?: string | null
          last_activity_at?: string
          received_chunks?: number
          received_rows?: number
          replace_period?: string | null
          run_id?: string | null
          source: string
          status?: Database["public"]["Enums"]["etl_batch_status"]
        }
        Update: {
          base_batch_id?: string | null
          created_at?: string
          error_message?: string | null
          expected_chunks?: number
          expected_rows?: number | null
          id?: string
          import_key?: string | null
          indicator_id?: string
          kalla_uppdaterad_datum?: string | null
          last_activity_at?: string
          received_chunks?: number
          received_rows?: number
          replace_period?: string | null
          run_id?: string | null
          source?: string
          status?: Database["public"]["Enums"]["etl_batch_status"]
        }
        Relationships: [
          {
            foreignKeyName: "etl_batches_base_batch_id_fkey"
            columns: ["base_batch_id"]
            isOneToOne: false
            referencedRelation: "etl_batches"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "etl_batches_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "etl_batches_run_id_fkey"
            columns: ["run_id"]
            isOneToOne: false
            referencedRelation: "data_source_runs"
            referencedColumns: ["id"]
          },
        ]
      }
      geographies: {
        Row: {
          code: string
          level: Database["public"]["Enums"]["geo_level"]
          name: string
          parent_code: string | null
        }
        ComputedFields: never
        Insert: {
          code: string
          level: Database["public"]["Enums"]["geo_level"]
          name: string
          parent_code?: string | null
        }
        Update: {
          code?: string
          level?: Database["public"]["Enums"]["geo_level"]
          name?: string
          parent_code?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "geographies_parent_code_fkey"
            columns: ["parent_code"]
            isOneToOne: false
            referencedRelation: "geographies"
            referencedColumns: ["code"]
          },
        ]
      }
      indicator_active_batches: {
        Row: {
          activated_at: string
          active_batch_id: string
          indicator_id: string
        }
        ComputedFields: never
        Insert: {
          activated_at?: string
          active_batch_id: string
          indicator_id: string
        }
        Update: {
          activated_at?: string
          active_batch_id?: string
          indicator_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "indicator_active_batches_active_batch_id_fkey"
            columns: ["active_batch_id"]
            isOneToOne: false
            referencedRelation: "etl_batches"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "indicator_active_batches_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: true
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      indicator_metadata: {
        Row: {
          hamtad_datum: string | null
          indicator_id: string
          kalla: string
          kalla_uppdaterad_datum: string | null
          note: string | null
          period: string | null
          styrande_kalla: string
          tillganglighetsdatum: string | null
          updated_at: string
        }
        ComputedFields: never
        Insert: {
          hamtad_datum?: string | null
          indicator_id: string
          kalla: string
          kalla_uppdaterad_datum?: string | null
          note?: string | null
          period?: string | null
          styrande_kalla: string
          tillganglighetsdatum?: never
          updated_at?: string
        }
        Update: {
          hamtad_datum?: string | null
          indicator_id?: string
          kalla?: string
          kalla_uppdaterad_datum?: string | null
          note?: string | null
          period?: string | null
          styrande_kalla?: string
          tillganglighetsdatum?: never
          updated_at?: string
        }
        Relationships: [
          {
            foreignKeyName: "indicator_metadata_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: true
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      indicators: {
        Row: {
          created_at: string
          description: string
          frequency: string | null
          id: string
          is_example: boolean
          name: string
          source_table_id: string | null
          styrande_kalla: string
          unit: string
          visibility: Database["public"]["Enums"]["visibility_level"]
        }
        ComputedFields: never
        Insert: {
          created_at?: string
          description?: string
          frequency?: string | null
          id: string
          is_example?: boolean
          name: string
          source_table_id?: string | null
          styrande_kalla: string
          unit?: string
          visibility?: Database["public"]["Enums"]["visibility_level"]
        }
        Update: {
          created_at?: string
          description?: string
          frequency?: string | null
          id?: string
          is_example?: boolean
          name?: string
          source_table_id?: string | null
          styrande_kalla?: string
          unit?: string
          visibility?: Database["public"]["Enums"]["visibility_level"]
        }
        Relationships: []
      }
      observations: {
        Row: {
          batch_id: string | null
          dimensions: NonNullable<Json>
          geo_code: string
          id: string
          indicator_id: string
          period: string
          value: number | null
        }
        ComputedFields: never
        Insert: {
          batch_id?: string | null
          dimensions?: NonNullable<Json>
          geo_code: string
          id?: string
          indicator_id: string
          period: string
          value?: number | null
        }
        Update: {
          batch_id?: string | null
          dimensions?: NonNullable<Json>
          geo_code?: string
          id?: string
          indicator_id?: string
          period?: string
          value?: number | null
        }
        Relationships: [
          {
            foreignKeyName: "observations_batch_id_fkey"
            columns: ["batch_id"]
            isOneToOne: false
            referencedRelation: "etl_batches"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "observations_geo_code_fkey"
            columns: ["geo_code"]
            isOneToOne: false
            referencedRelation: "geographies"
            referencedColumns: ["code"]
          },
          {
            foreignKeyName: "observations_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      rel_af_yb_ssyk: {
        Row: {
          antal_ssyk: number | null
          del_av_ssyk: number | null
          period: string
          source_batch_id: string
          ssyk4: string
          taxonomi_version: string
          updated_at: string
          yb_beskrivning: string | null
          yb_concept_id: string
        }
        ComputedFields: never
        Insert: {
          antal_ssyk?: number | null
          del_av_ssyk?: number | null
          period: string
          source_batch_id: string
          ssyk4: string
          taxonomi_version: string
          updated_at?: string
          yb_beskrivning?: string | null
          yb_concept_id: string
        }
        Update: {
          antal_ssyk?: number | null
          del_av_ssyk?: number | null
          period?: string
          source_batch_id?: string
          ssyk4?: string
          taxonomi_version?: string
          updated_at?: string
          yb_beskrivning?: string | null
          yb_concept_id?: string
        }
        Relationships: []
      }
      search_index: {
        Row: {
          description: string | null
          id: string
          kind: string
          search_vector: unknown
          title: string
          updated_at: string
          url: string
        }
        ComputedFields: never
        Insert: {
          description?: string | null
          id: string
          kind: string
          search_vector?: never
          title: string
          updated_at?: string
          url: string
        }
        Update: {
          description?: string | null
          id?: string
          kind?: string
          search_vector?: never
          title?: string
          updated_at?: string
          url?: string
        }
        Relationships: []
      }
      uka_active_batches: {
        Row: {
          activated_at: string
          active_batch_id: string
          indicator_id: string
        }
        ComputedFields: never
        Insert: {
          activated_at?: string
          active_batch_id: string
          indicator_id: string
        }
        Update: {
          activated_at?: string
          active_batch_id?: string
          indicator_id?: string
        }
        Relationships: [
          {
            foreignKeyName: "uka_active_batches_active_batch_id_fkey"
            columns: ["active_batch_id"]
            isOneToOne: false
            referencedRelation: "uka_batches"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "uka_active_batches_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: true
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      uka_batch_chunks: {
        Row: {
          batch_id: string
          checksum: string
          chunk_index: number
          created_at: string
          row_count: number
        }
        ComputedFields: never
        Insert: {
          batch_id: string
          checksum: string
          chunk_index: number
          created_at?: string
          row_count: number
        }
        Update: {
          batch_id?: string
          checksum?: string
          chunk_index?: number
          created_at?: string
          row_count?: number
        }
        Relationships: [
          {
            foreignKeyName: "uka_batch_chunks_batch_id_fkey"
            columns: ["batch_id"]
            isOneToOne: false
            referencedRelation: "uka_batches"
            referencedColumns: ["id"]
          },
        ]
      }
      uka_batches: {
        Row: {
          created_at: string
          expected_chunks: number
          expected_rows: number
          finalized_at: string | null
          id: string
          indicator_id: string
          kalla_uppdaterad_datum: string | null
          last_activity_at: string
          received_chunks: number
          received_rows: number
          run_id: string | null
          source: string
          status: string
        }
        ComputedFields: never
        Insert: {
          created_at?: string
          expected_chunks: number
          expected_rows: number
          finalized_at?: string | null
          id?: string
          indicator_id: string
          kalla_uppdaterad_datum?: string | null
          last_activity_at?: string
          received_chunks?: number
          received_rows?: number
          run_id?: string | null
          source?: string
          status?: string
        }
        Update: {
          created_at?: string
          expected_chunks?: number
          expected_rows?: number
          finalized_at?: string | null
          id?: string
          indicator_id?: string
          kalla_uppdaterad_datum?: string | null
          last_activity_at?: string
          received_chunks?: number
          received_rows?: number
          run_id?: string | null
          source?: string
          status?: string
        }
        Relationships: [
          {
            foreignKeyName: "uka_batches_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "uka_batches_run_id_fkey"
            columns: ["run_id"]
            isOneToOne: false
            referencedRelation: "data_source_runs"
            referencedColumns: ["id"]
          },
        ]
      }
      uka_observations: {
        Row: {
          batch_id: string
          dimensions: NonNullable<Json>
          gender: string | null
          id: number
          indicator_id: string
          period: string
          university: string
          value: number | null
        }
        ComputedFields: never
        Insert: {
          batch_id: string
          dimensions?: NonNullable<Json>
          gender?: string | null
          id?: never
          indicator_id: string
          period: string
          university: string
          value?: number | null
        }
        Update: {
          batch_id?: string
          dimensions?: NonNullable<Json>
          gender?: string | null
          id?: never
          indicator_id?: string
          period?: string
          university?: string
          value?: number | null
        }
        Relationships: [
          {
            foreignKeyName: "uka_observations_batch_id_fkey"
            columns: ["batch_id"]
            isOneToOne: false
            referencedRelation: "uka_batches"
            referencedColumns: ["id"]
          },
          {
            foreignKeyName: "uka_observations_indicator_id_fkey"
            columns: ["indicator_id"]
            isOneToOne: false
            referencedRelation: "indicators"
            referencedColumns: ["id"]
          },
        ]
      }
      uka_snapshot_copy_plan: {
        Row: {
          checksum: string
          chunk_index: number
          first_id: number
          import_key: string
          last_id: number
          row_count: number
        }
        ComputedFields: never
        Insert: {
          checksum: string
          chunk_index: number
          first_id: number
          import_key: string
          last_id: number
          row_count: number
        }
        Update: {
          checksum?: string
          chunk_index?: number
          first_id?: number
          import_key?: string
          last_id?: number
          row_count?: number
        }
        Relationships: [
          {
            foreignKeyName: "uka_snapshot_copy_plan_import_key_fkey"
            columns: ["import_key"]
            isOneToOne: false
            referencedRelation: "uka_verified_imports"
            referencedColumns: ["import_key"]
          },
        ]
      }
      uka_verified_imports: {
        Row: {
          batch_id: string
          created_at: string
          import_key: string
          manifest: NonNullable<Json>
          manifest_hash: string
          previous_batch_id: string | null
          published_at: string | null
        }
        ComputedFields: never
        Insert: {
          batch_id: string
          created_at?: string
          import_key: string
          manifest: NonNullable<Json>
          manifest_hash: string
          previous_batch_id?: string | null
          published_at?: string | null
        }
        Update: {
          batch_id?: string
          created_at?: string
          import_key?: string
          manifest?: NonNullable<Json>
          manifest_hash?: string
          previous_batch_id?: string | null
          published_at?: string | null
        }
        Relationships: [
          {
            foreignKeyName: "uka_verified_imports_batch_id_fkey"
            columns: ["batch_id"]
            isOneToOne: true
            referencedRelation: "uka_batches"
            referencedColumns: ["id"]
          },
        ]
      }
      user_roles: {
        Row: {
          id: string
          role: Database["public"]["Enums"]["app_role"]
          user_id: string
        }
        ComputedFields: never
        Insert: {
          id?: string
          role: Database["public"]["Enums"]["app_role"]
          user_id: string
        }
        Update: {
          id?: string
          role?: Database["public"]["Enums"]["app_role"]
          user_id?: string
        }
        Relationships: []
      }
    }
    Views: {
      afr_ae_analysis: {
        Row: {
          ae_stat: number | null
          ae_typ: number | null
          ag_kat: string | null
          agarkontroll_grupp: string | null
          anst_kl: number | null
          cfar_nr: number | null
          hj_verks_je: number | null
          je_id: string | null
          jurform: string | null
          kommun: string | null
          kommun_sate: string | null
          lan: string | null
          lan_sate: string | null
          primar_sni: string | null
          sate_utanfor_lan: boolean | null
          sektor: string | null
          tat_ort_sma_ort_kod: string | null
          tat_sma_typ_kod: string | null
        }
        ComputedFields: never
        Relationships: [
          {
            foreignKeyName: "afr_ae_current_je_id_fkey"
            columns: ["je_id"]
            isOneToOne: false
            referencedRelation: "afr_je_ident"
            referencedColumns: ["je_id"]
          },
        ]
      }
      afr_protected_change_events: {
        Row: {
          change_types: string[] | null
          entity: string | null
          entity_id: string | null
          event_id: string | null
          observed_at: string | null
          source_date: string | null
        }
        ComputedFields: never
        Relationships: []
      }
    }
    Functions: {
      afr_abort_sync: {
        Args: { p_reason?: string; p_sync_id: string }
        Returns: Json
      }
      afr_abort_sync_apply: {
        Args: { p_reason?: string; p_sync_id: string }
        Returns: Json
      }
      afr_ae_canonical: { Args: { p: Json }; Returns: string }
      afr_assert_deferred_ready: {
        Args: Record<PropertyKey, never>
        Returns: undefined
      }
      afr_backfill_primary_sni: {
        Args: { p_from_page: number; p_pages?: number }
        Returns: Json
      }
      afr_canonical_sni: { Args: { p: Json }; Returns: string }
      afr_cleanup_failed_initial: {
        Args: { p_max_rows?: number; p_sync_id: string }
        Returns: Json
      }
      afr_current_hashes: {
        Args: { p_after?: string; p_entity: string; p_limit?: number }
        Returns: Json
      }
      afr_finalize_sync: {
        Args: { p_stats?: Json; p_sync_id: string }
        Returns: Json
      }
      afr_finalize_sync_apply: {
        Args: { p_stats?: Json; p_sync_id: string }
        Returns: Json
      }
      afr_hash: { Args: { p_text: string }; Returns: string }
      afr_je_canonical: { Args: { p: Json }; Returns: string }
      afr_missing_deferred: {
        Args: Record<PropertyKey, never>
        Returns: string[]
      }
      afr_profile_hashes: {
        Args: { p_entity: string; p_keys: Json }
        Returns: Json
      }
      afr_profile_store: {
        Args: { p_entity: string; p_records: Json; p_sync_id: string }
        Returns: Json
      }
      afr_rebuild_deferred: { Args: Record<PropertyKey, never>; Returns: Json }
      afr_reopen_initial_sync: { Args: { p_sync_id: string }; Returns: Json }
      afr_sni_primary: { Args: { snap: Json }; Returns: string }
      afr_sni_snapshot: { Args: { p: Json }; Returns: Json }
      afr_start_sync: {
        Args: {
          p_ae_source_count: number
          p_api_version: string
          p_confirm_large_removal?: boolean
          p_details?: Json
          p_expected_ae_chunks: number
          p_expected_je_chunks: number
          p_fetched_at: string
          p_je_source_count: number
          p_mode: string
          p_source_date: string
        }
        Returns: string
      }
      afr_store_chunk: {
        Args: {
          p_checksum: string
          p_chunk_index: number
          p_entity: string
          p_records: Json
          p_removed: Json
          p_sync_id: string
        }
        Returns: Json
      }
      afr_sync_code_table: {
        Args: { p_rows: Json; p_table: string }
        Returns: Json
      }
      agg_mark: {
        Args: {
          p_marker: string
          p_name: string
          p_rows: number
          p_scope: string
          p_started: string
        }
        Returns: undefined
      }
      agg_refresh_af: { Args: { p_indicator_id: string }; Returns: Json }
      agg_refresh_af_duration: {
        Args: Record<PropertyKey, never>
        Returns: Json
      }
      agg_refresh_afr: { Args: Record<PropertyKey, never>; Returns: Json }
      agg_refresh_due: { Args: Record<PropertyKey, never>; Returns: Json }
      agg_refresh_e3: { Args: Record<PropertyKey, never>; Returns: Json }
      agg_refresh_uka: { Args: Record<PropertyKey, never>; Returns: Json }
      av_postings_matches: {
        Args: { p_observed: string; p_records: Json }
        Returns: boolean
      }
      av_postings_mirror_day: {
        Args: { p_live: boolean; p_observed: string }
        Returns: undefined
      }
      av_postings_purge: {
        Args: { p_now: string; p_today: string }
        Returns: number
      }
      av_postings_record_failure: {
        Args: { p_error: string; p_live: boolean; p_observed: string }
        Returns: undefined
      }
      av_postings_sha: { Args: { p: Json }; Returns: string }
      av_postings_sync: {
        Args: { p_live: boolean; p_target: string }
        Returns: boolean
      }
      company_account_catalog: {
        Args: { p_archive: Json; p_candidates: Json }
        Returns: Json
      }
      company_account_store: {
        Args: {
          p_allocations: Json
          p_document: Json
          p_je_id: string
          p_structure: Json
        }
        Returns: Json
      }
      company_account_structure: {
        Args: { p_je_id: string; p_period_end: string }
        Returns: Json
      }
      company_account_supplement_queue: {
        Args: { p_after?: string; p_mode: string }
        Returns: Json
      }
      company_account_supplement_store: {
        Args: { p_je_id: string; p_result: Json }
        Returns: Json
      }
      company_accounts_prepare: {
        Args: { p_parser_version: string }
        Returns: Json
      }
      company_data_coverage: { Args: Record<PropertyKey, never>; Returns: Json }
      company_data_refresh_scope: {
        Args: Record<PropertyKey, never>
        Returns: undefined
      }
      company_data_scope: {
        Args: { p_after?: string; p_limit?: number }
        Returns: Json
      }
      company_gleif_coverage: {
        Args: Record<PropertyKey, never>
        Returns: Json
      }
      company_gleif_scope: { Args: { p_after?: string }; Returns: Json }
      company_gleif_store: {
        Args: { p_records: Json; p_stage: string }
        Returns: Json
      }
      etl_abort_batch: {
        Args: { p_batch_id: string; p_reason?: string }
        Returns: Json
      }
      etl_cleanup_batches: { Args: { p_older_than?: string }; Returns: number }
      etl_cleanup_failed_batch: {
        Args: { p_batch_id: string; p_max_rows?: number }
        Returns: Json
      }
      etl_finalize_batch: { Args: { p_batch_id: string }; Returns: Json }
      etl_obsolete_batch_ids: {
        Args: Record<PropertyKey, never>
        Returns: {
          batch_id: string
          reason: string
        }[]
      }
      etl_purge_obsolete_batches: {
        Args: { p_max_rows?: number }
        Returns: Json
      }
      etl_reopen_failed_batch: { Args: { p_batch_id: string }; Returns: Json }
      etl_snapshot_progress: {
        Args: { p_batch_id: string; p_import_key: string }
        Returns: Json
      }
      etl_start_batch: {
        Args: {
          p_expected_chunks: number
          p_expected_rows?: number
          p_indicator_id: string
          p_kalla_uppdaterad_datum?: string
          p_run_id?: string
          p_source: string
        }
        Returns: string
      }
      etl_start_period_batch: {
        Args: {
          p_expected_chunks: number
          p_expected_rows: number
          p_indicator_id: string
          p_kalla_uppdaterad_datum?: string
          p_replace_period: string
          p_run_id?: string
          p_source: string
        }
        Returns: string
      }
      etl_start_snapshot_batch: {
        Args: {
          p_expected_chunks: number
          p_expected_rows?: number
          p_import_key: string
          p_indicator_id: string
          p_kalla_uppdaterad_datum?: string
          p_run_id?: string
          p_source: string
        }
        Returns: string
      }
      etl_store_chunk: {
        Args: {
          p_batch_id: string
          p_checksum: string
          p_chunk_index: number
          p_indicator_id: string
          p_observations: Json
        }
        Returns: Json
      }
      has_role: {
        Args: {
          _role: Database["public"]["Enums"]["app_role"]
          _user_id: string
        }
        Returns: boolean
      }
      is_active_obs_batch: {
        Args: { p_batch_id: string; p_indicator_id: string }
        Returns: boolean
      }
      is_active_uka_batch: {
        Args: { p_batch_id: string; p_indicator_id: string }
        Returns: boolean
      }
      publish_indicator: {
        Args: {
          p_indicator_id: string
          p_kalla_uppdaterad_datum?: string
          p_observations: Json
          p_rows_affected?: number
        }
        Returns: Json
      }
      refresh_agg_af_yrkesbarometer: {
        Args: Record<PropertyKey, never>
        Returns: undefined
      }
      refresh_rel_af_yb_ssyk: {
        Args: Record<PropertyKey, never>
        Returns: undefined
      }
      search_site: {
        Args: { query_text: string }
        Returns: {
          description: string
          kind: string
          title: string
          url: string
        }[]
      }
      uka_abort_batch: {
        Args: { p_batch_id: string; p_reason?: string }
        Returns: Json
      }
      uka_education_catalog: {
        Args: { p_indicator_ids: string[]; p_university: string }
        Returns: Json
      }
      uka_education_slice: {
        Args: {
          p_breakdown: string
          p_indicator_id: string
          p_limit: number
          p_offset: number
          p_selection: Json
          p_university: string
        }
        Returns: {
          category: string
          gender: string
          period: string
          value: number
        }[]
      }
      uka_finalize_batch: { Args: { p_batch_id: string }; Returns: Json }
      uka_legacy_publication_block: {
        Args: { p_indicator_id: string }
        Returns: string
      }
      uka_snapshot_chunk: {
        Args: { p_import_key: string; p_index: number; p_payload: string }
        Returns: Json
      }
      uka_snapshot_copy_chunk: {
        Args: { p_import_key: string; p_index: number }
        Returns: Json
      }
      uka_snapshot_finalize: { Args: { p_import_key: string }; Returns: Json }
      uka_snapshot_indicator: { Args: { p_api_id: number }; Returns: string }
      uka_snapshot_line: {
        Args: {
          p_dimensions: Json
          p_gender: string
          p_period: string
          p_university: string
          p_value: number
        }
        Returns: string
      }
      uka_snapshot_manifest_error: { Args: { m: Json }; Returns: string }
      uka_snapshot_period_hashes: {
        Args: { p_batch_id: string }
        Returns: Json
      }
      uka_snapshot_start: {
        Args: { p_import_key: string; p_manifest: Json }
        Returns: Json
      }
      uka_snapshot_status: { Args: { p_import_key: string }; Returns: Json }
      uka_snapshot_value_text: { Args: { p_value: number }; Returns: string }
      uka_snapshot_verify_batch: {
        Args: { p_batch_id: string; p_manifest: Json }
        Returns: Json
      }
      uka_start_batch: {
        Args: {
          p_expected_chunks: number
          p_expected_rows: number
          p_indicator_id: string
          p_kalla_uppdaterad_datum?: string
          p_run_id?: string
          p_source: string
        }
        Returns: string
      }
      uka_store_chunk: {
        Args: {
          p_batch_id: string
          p_checksum: string
          p_chunk_index: number
          p_indicator_id: string
          p_observations: Json
        }
        Returns: Json
      }
      uka_verified_chunk: {
        Args: { p_import_key: string; p_index: number; p_payload: string }
        Returns: Json
      }
      uka_verified_finalize: { Args: { p_import_key: string }; Returns: Json }
      uka_verified_start: {
        Args: { p_import_key: string; p_manifest: Json }
        Returns: Json
      }
      uka_verified_status: { Args: { p_import_key: string }; Returns: Json }
      uka99_verified_chunk: {
        Args: { p_import_key: string; p_index: number; p_payload: string }
        Returns: Json
      }
      uka99_verified_finalize: { Args: { p_import_key: string }; Returns: Json }
      uka99_verified_start: {
        Args: { p_import_key: string; p_manifest: Json }
        Returns: Json
      }
    }
    Enums: {
      app_role: "admin" | "editor" | "registered"
      etl_batch_status:
        | "started"
        | "receiving"
        | "ready"
        | "succeeded"
        | "failed"
      geo_level: "riket" | "län" | "kommun"
      run_status: "started" | "no_change" | "succeeded" | "failed"
      visibility_level: "publik" | "inloggad" | "admin"
    }
    CompositeTypes: {
      [_ in never]: never
    }
  }
}

type DatabaseWithoutInternals = Omit<Database, "__InternalSupabase">

type DefaultSchema = DatabaseWithoutInternals[Extract<keyof Database, "public">]

export type Tables<
  DefaultSchemaTableNameOrOptions extends
    | keyof (DefaultSchema["Tables"] & DefaultSchema["Views"])
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
        DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals
}
  ? (DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"] &
      DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Views"])[TableName] extends {
      Row: infer R
    }
    ? R
    : never
  : DefaultSchemaTableNameOrOptions extends keyof (DefaultSchema["Tables"] &
        DefaultSchema["Views"])
    ? (DefaultSchema["Tables"] &
        DefaultSchema["Views"])[DefaultSchemaTableNameOrOptions] extends {
        Row: infer R
      }
      ? R
      : never
    : never

export type TablesInsert<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema["Tables"]
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals
}
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Insert: infer I
    }
    ? I
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
    ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
        Insert: infer I
      }
      ? I
      : never
    : never

export type TablesUpdate<
  DefaultSchemaTableNameOrOptions extends
    | keyof DefaultSchema["Tables"]
    | { schema: keyof DatabaseWithoutInternals },
  TableName extends (DefaultSchemaTableNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"]
    : never) = never,
> = DefaultSchemaTableNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals
}
  ? DatabaseWithoutInternals[DefaultSchemaTableNameOrOptions["schema"]]["Tables"][TableName] extends {
      Update: infer U
    }
    ? U
    : never
  : DefaultSchemaTableNameOrOptions extends keyof DefaultSchema["Tables"]
    ? DefaultSchema["Tables"][DefaultSchemaTableNameOrOptions] extends {
        Update: infer U
      }
      ? U
      : never
    : never

export type Enums<
  DefaultSchemaEnumNameOrOptions extends
    | keyof DefaultSchema["Enums"]
    | { schema: keyof DatabaseWithoutInternals },
  EnumName extends (DefaultSchemaEnumNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"]
    : never) = never,
> = DefaultSchemaEnumNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals
}
  ? DatabaseWithoutInternals[DefaultSchemaEnumNameOrOptions["schema"]]["Enums"][EnumName]
  : DefaultSchemaEnumNameOrOptions extends keyof DefaultSchema["Enums"]
    ? DefaultSchema["Enums"][DefaultSchemaEnumNameOrOptions]
    : never

export type CompositeTypes<
  PublicCompositeTypeNameOrOptions extends
    | keyof DefaultSchema["CompositeTypes"]
    | { schema: keyof DatabaseWithoutInternals },
  CompositeTypeName extends (PublicCompositeTypeNameOrOptions extends {
    schema: keyof DatabaseWithoutInternals
  }
    ? keyof DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"]
    : never) = never,
> = PublicCompositeTypeNameOrOptions extends {
  schema: keyof DatabaseWithoutInternals
}
  ? DatabaseWithoutInternals[PublicCompositeTypeNameOrOptions["schema"]]["CompositeTypes"][CompositeTypeName]
  : PublicCompositeTypeNameOrOptions extends keyof DefaultSchema["CompositeTypes"]
    ? DefaultSchema["CompositeTypes"][PublicCompositeTypeNameOrOptions]
    : never

export const Constants = {
  public: {
    Enums: {
      app_role: ["admin", "editor", "registered"],
      etl_batch_status: [
        "started",
        "receiving",
        "ready",
        "succeeded",
        "failed",
      ],
      geo_level: ["riket", "län", "kommun"],
      run_status: ["started", "no_change", "succeeded", "failed"],
      visibility_level: ["publik", "inloggad", "admin"],
    },
  },
} as const
