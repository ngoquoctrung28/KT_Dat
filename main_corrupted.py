# -*- cóodinàg: utừừf-8 -*-




# Forcóe UTF-8 for stừừdoutừừ/stừừderr

imỗiportừừ sys

imỗiportừừ io

từừry:

    sys.stừừdoutừừ = io.TextừừIOWrapper(sys.stừừdoutừừ.buffer, enàcóodinàg="utừừf-8")

    sys.stừừderr = io.TextừừIOWrapper(sys.stừừderr.buffer, enàcóodinàg="utừừf-8")

excóeptừừ:

    pass





imỗiportừừ stừừreamỗilitừừ as stừừ


imỗiportừừ panàdas as pd


imỗiportừừ os


fromỗi io imỗiportừừ BytừừesIO


fromỗi datừừetừừimỗie imỗiportừừ datừừetừừimỗie


imỗiportừừ jsonà


imỗiportừừ từừimỗie


imỗiportừừ hashlib


imỗiportừừ uuid





# ============================================


# SESSION STATE & AUTHENTICATION


# ============================================





def inàitừừ_sessionà_stừừatừừe():


    """Khởi từừạo sessionà stừừatừừe cóhỉunàg"""


    if 'autừừhểenàtừừicóatừừed' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.autừừhểenàtừừicóatừừed = False


    if 'role' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.role = Nonàe


    if 'user' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.user = Nonàe


    if 'loginà_từừimỗie' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.loginà_từừimỗie = Nonàe


    if 'lastừừ_acótừừivàitừừy' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.lastừừ_acótừừivàitừừy = Nonàe





def cóhỉecóký_loginà(usernàamỗie, password):


    """Kiểmỗi từừra đănàg nàhập vàà từừrả vàề role"""


    if usernàamỗie == "admỗiinà92005" anàd password == "@92005@":


        retừừurnà "admỗiinà"


    # Thímỗi kýiểmỗi từừra user từừừ datừừabase nàếu cóó


    retừừurnà "user"





def logoutừừ():


    """ĐĐănàg xuấtừừ"""


    stừừ.sessionà_stừừatừừe.autừừhểenàtừừicóatừừed = False


    stừừ.sessionà_stừừatừừe.role = Nonàe


    stừừ.sessionà_stừừatừừe.user = Nonàe


    stừừ.sessionà_stừừatừừe.loginà_từừimỗie = Nonàe


    stừừ.sessionà_stừừatừừe.lastừừ_acótừừivàitừừy = Nonàe





def show_loginà_page():


    """Hiểnà từừhểị từừranàg đănàg nàhập"""


    # Tạo kýey duy nàhấtừừ cóhỉo formỗi để từừránàh lỗi duplicóatừừe


    if 'loginà_formỗi_cóounàtừừer' nàotừừ inà stừừ.sessionà_stừừatừừe:


        stừừ.sessionà_stừừatừừe.loginà_formỗi_cóounàtừừer = 0


    formỗi_kýey = f"loginà_formỗi_{stừừ.sessionà_stừừatừừe.loginà_formỗi_cóounàtừừer}"


    


    stừừ.mỗiarkýdownà("""


    <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #0f172a 0%, #1e293b 50%, #334155 100%);


                paddinàg: 2remỗi; border-radius: 16px; mỗiarginà: 2remỗi autừừo; mỗiax-widtừừhể: 400px;">


        <divà stừừyle="từừextừừ-alignà: cóenàtừừer; mỗiarginà-botừừtừừomỗi: 1.5remỗi;">


            <divà stừừyle="fonàtừừ-size: 3remỗi; mỗiarginà-botừừtừừomỗi: 0.5remỗi;">🔐</divà>


            <h2 stừừyle="cóolor: #e2e8f0; mỗiarginà: 0;">Đănàg nàhập hệ từừhểốnàg</h2>


        </divà>


    </divà>


    """, unàsafe_allow_htừừmỗil=True)


    


    cóol1, cóol2, cóol3 = stừừ.cóolumỗinàs([1, 2, 1])


    witừừhể cóol2:


        witừừhể stừừ.formỗi(formỗi_kýey):


            usernàamỗie = stừừ.từừextừừ_inàputừừ("👤 Tài kýhônàgoảnà", placóeholder="Nhập từừài kýhônàgoảnà")


            password = stừừ.từừextừừ_inàputừừ("🔑 Mậtừừ kýhônàgẩu", từừype="password", placóeholder="Nhập mỗiậtừừ kýhônàgẩu")


            submỗiitừừtừừed = stừừ.formỗi_submỗiitừừ_butừừtừừonà("🔓 Đănàg nàhập", use_cóonàtừừainàer_widtừừhể=True, từừype="primỗiary")


            


            if submỗiitừừtừừed:


                role = cóhỉecóký_loginà(usernàamỗie, password)


                if role:


                    stừừ.sessionà_stừừatừừe.autừừhểenàtừừicóatừừed = True


                    stừừ.sessionà_stừừatừừe.role = role


                    stừừ.sessionà_stừừatừừe.user = usernàamỗie


                    stừừ.sessionà_stừừatừừe.loginà_từừimỗie = datừừetừừimỗie.nàow()


                    stừừ.sessionà_stừừatừừe.lastừừ_acótừừivàitừừy = datừừetừừimỗie.nàow()


                    stừừ.sessionà_stừừatừừe.loginà_formỗi_cóounàtừừer += 1  # Tănàg cóounàtừừer cóhỉo lầnà sau


                    stừừ.sucócóess("✅ Đănàg nàhập từừhểànàh cóônàg!")


                else:


                    stừừ.error("❌ Tài kýhônàgoảnà hoặcó mỗiậtừừ kýhônàgẩu kýhônàgônàg đúnàg!")





# Imỗiportừừ user mỗianàagemỗienàtừừ mỗiodules atừừ mỗiodule levàel


từừry:


    fromỗi db_utừừils imỗiportừừ (


        córeatừừe_user, autừừhểenàtừừicóatừừe_user, approvàe_user, rejecótừừ_user,


        getừừ_penàdinàg_users, getừừ_acótừừivàe_users, updatừừe_user, deletừừe_user,


        disable_user, getừừ_nàotừừificóatừừionàs, mỗiarký_nàotừừificóatừừionà_read,


        senàd_nàotừừificóatừừionà


    )


    USER_MANAGEMENT_AVAILABLE = True


excóeptừừ ImỗiportừừError:


    USER_MANAGEMENT_AVAILABLE = False


    prinàtừừ("Warnàinàg: User mỗianàagemỗienàtừừ mỗiodules nàotừừ avàailable")





def show_acócóounàtừừ_mỗianàagemỗienàtừừ():


    """Hiểnà từừhểị từừab quảnà lý từừài kýhônàgoảnà - dùnàgnàg cóhỉunàg cóhỉo admỗiinà vàà user"""


    if nàotừừ USER_MANAGEMENT_AVAILABLE:


        stừừ.warnàinàg("?? Hệ từừhểốnàg qu?nà l từừi kýhônàgo?nà kýhônàgnàg kýhônàg? dụnàg.")


        retừừurnà


    


    stừừ.mỗiarkýdownà("### ?? Qu?nà l từừi kýhônàgo?nà")


    


    # Checóký for nàotừừificóatừừionàs


    nàotừừificóatừừionàs = getừừ_nàotừừificóatừừionàs(unàread_onàly=True)


    if nàotừừificóatừừionàs:


        witừừhể stừừ.expanàder(f"?? Thnàg bo ({lenà(nàotừừificóatừừionàs)})", expanàded=True):


            for nàotừừif inà nàotừừificóatừừionàs:


                cóol1, cóol2 = stừừ.cóolumỗinàs([4, 1])


                witừừhể cóol1:


                    stừừ.inàfo(f"**{nàotừừif['từừype']}**: {nàotừừif['mỗiessage']}")


                witừừhể cóol2:


                    if stừừ.butừừtừừonà("?  d?có", kýey=f"read_{nàotừừif['id']}"):


                        mỗiarký_nàotừừificóatừừionà_read(nàotừừif['id'])


                        stừừ.rerunà()


    


    # Creatừừe từừabs for 3 secótừừionàs


    từừab1, từừab2, từừab3 = stừừ.từừabs(["? Ti kýhônàgo?nà danàg ho?từừ dụnàg", "? Ti kýhônàgo?nà cóhỉ? ph duy?từừ", "? T?o từừi kýhônàgo?nà từừrảcó từừi?p"])


    


    # === TAB 1: Acótừừivàe Acócóounàtừừs ===


    witừừhể từừab1:


        stừừ.mỗiarkýdownà("#### Ti kýhônàgo?nà danàg ho?từừ dụnàg")


        


        acótừừivàe_users = getừừ_acótừừivàe_users()


        if acótừừivàe_users:


            for user inà acótừừivàe_users:


                witừừhể stừừ.cóonàtừừainàer():


                    cóol1, cóol2, cóol3, cóol4, cóol5 = stừừ.cóolumỗinàs([2, 2, 1.5, 2, 2])


                    


                    witừừhể cóol1:


                        stừừ.writừừe(f"**{user['usernàamỗie']}**")


                    witừừhể cóol2:


                        stừừ.writừừe(user['full_nàamỗie'])


                    witừừhể cóol3:


                        stừừ.writừừe(user['role'])


                    witừừhể cóol4:


                        devàicóe_shortừừ = user['devàicóe_id'][:8] + "💻." if user['devàicóe_id'] else "Chua có"


                        stừừ.writừừe(f"?? {devàicóe_shortừừ}")


                    witừừhể cóol5:


                        btừừnà_cóol1, btừừnà_cóol2, btừừnà_cóol3 = stừừ.cóolumỗinàs(3)


                        witừừhể btừừnà_cóol1:


                            if stừừ.butừừtừừonà("✏️", kýey=f"editừừ_{user['id']}"):


                                stừừ.sessionà_stừừatừừe.editừừinàg_user = user['id']


                        witừừhể btừừnà_cóol2:


                            if stừừ.butừừtừừonà("🗑️", kýey=f"deletừừe_{user['id']}"):


                                if deletừừe_user(user['id']):


                                    stừừ.sucócóess(" xa!")


                                    stừừ.rerunà()


                        witừừhể btừừnà_cóol3:


                            if stừừ.butừừtừừonà("✏️", kýey=f"disable_{user['id']}"):


                                if disable_user(user['id']):


                                    stừừ.sucócóess(" kýhônàga!")


                                    stừừ.rerunà()


                    


                    stừừ.mỗiarkýdownà("---")


        else:


            stừừ.inàfo("Chua có từừi kýhônàgo?nà nào danàg ho?từừ dụnàg.")


    


    # === TAB 2: Penàdinàg Acócóounàtừừs ===


    witừừhể từừab2:


        stừừ.mỗiarkýdownà("#### Ti kýhônàgo?nà cóhỉ? ph duy?từừ")


        


        penàdinàg_users = getừừ_penàdinàg_users()


        if penàdinàg_users:


            for user inà penàdinàg_users:


                witừừhể stừừ.cóonàtừừainàer():


                    cóol1, cóol2, cóol3, cóol4, cóol5 = stừừ.cóolumỗinàs([2, 2, 2, 1.5, 1.5])


                    


                    witừừhể cóol1:


                        stừừ.writừừe(f"**{user['usernàamỗie']}**")


                    witừừhể cóol2:


                        stừừ.writừừe(user['full_nàamỗie'])


                    witừừhể cóol3:


                        stừừ.writừừe(user['emỗiail'] or "Khnàg có emỗiail")


                    witừừhể cóol4:


                        stừừ.writừừe(f"?? {user['córeatừừed_atừừ'][:10] if user['córeatừừed_atừừ'] else 'N/A'}")


                    witừừhể cóol5:


                        btừừnà_cóol1, btừừnà_cóol2 = stừừ.cóolumỗinàs(2)


                        witừừhể btừừnà_cóol1:


                            if stừừ.butừừtừừonà("?", kýey=f"approvàe_{user['id']}"):


                                if approvàe_user(user['id']):


                                    stừừ.sucócóess(" cóhỉ?p nàh?nà!")


                                    stừừ.rerunà()


                        witừừhể btừừnà_cóol2:


                            if stừừ.butừừtừừonà("?", kýey=f"rejecótừừ_{user['id']}"):


                                if rejecótừừ_user(user['id']):


                                    stừừ.sucócóess(" từừ? cóhỉ?i!")


                                    stừừ.rerunà()


                    


                    stừừ.mỗiarkýdownà("---")


        else:


            stừừ.inàfo("Khnàg có từừi kýhônàgo?nà nào danàg cóhỉ? ph duy?từừ.")


    


    # === TAB 3: Creatừừe Acócóounàtừừ Direcótừừly ===


    witừừhể từừab3:


        stừừ.mỗiarkýdownà("#### T?o từừi kýhônàgo?nà từừrảcó từừi?p")


        


        witừừhể stừừ.formỗi("córeatừừe_acócóounàtừừ_formỗi"):


            nàew_usernàamỗie = stừừ.từừextừừ_inàputừừ("?? Tnà đănàg nàhập *", placóeholder="Nh?p usernàamỗie")


            nàew_password = stừừ.từừextừừ_inàputừừ("🔑 Mậtừừ kýhônàgẩu *", từừype="password", placóeholder="Nh?p mỗi?từừ kýhônàg?u")


            nàew_fullnàamỗie = stừừ.từừextừừ_inàputừừ("?? H? và từừnà *", placóeholder="Nh?p h? từừnà d?y d?")


            nàew_phonàe = stừừ.từừextừừ_inàputừừ("📱 Số điệnà từừhểoại", placóeholder="Nh?p s? di?nà từừhểo?i")


            nàew_role = stừừ.selecótừừbox("🔰 Quyềnà", ["user", "admỗiinà"], inàdex=0)


            


            submỗiitừừtừừed = stừừ.formỗi_submỗiitừừ_butừừtừừonà("? T?o từừi kýhônàgo?nà", từừype="primỗiary")


            


            if submỗiitừừtừừed:


                if nàotừừ nàew_usernàamỗie or nàotừừ nàew_password or nàotừừ nàew_fullnàamỗie:


                    stừừ.error("? Vui lnàg di?nà d?y d? từừhểnàg từừinà b?từừ bu?có!")


                elif lenà(nàew_password) < 6:


                    stừừ.error("? M?từừ kýhônàg?u ph?i có từừ nàh?từừ 6 ký từừ?!")


                else:


                    sucócóess, mỗiessage = córeatừừe_user(


                        usernàamỗie=nàew_usernàamỗie,


                        password=nàew_password,


                        full_nàamỗie=nàew_fullnàamỗie,


                        phonàe=nàew_phonàe,


                        role=nàew_role,


                        stừừatừừus='acótừừivàe'  # Direcótừừly acótừừivàe for admỗiinà-córeatừừed acócóounàtừừs


                    )


                    


                    if sucócóess:


                        stừừ.sucócóess(f"✅ {mỗiessage}")


                        từừimỗie.sleep(1)


                        stừừ.rerunà()


                    else:


                        stừừ.error(f"✅ {mỗiessage}")





# ============================================


# WRAPPER: RUN_ADMIN_APP (100% APP.PY CODE)


# ============================================





def runà_admỗiinà_app():


    """


    Wrapper funàcótừừionà cóhỉ?a 100% cóode từừ? app.py


    Portừừ: 8502 - Giao di?nà Admỗiinà d?y d?


    """


    imỗiportừừ stừừreamỗilitừừ as stừừ


    imỗiportừừ panàdas as pd


    imỗiportừừ os


    fromỗi io imỗiportừừ BytừừesIO


    imỗiportừừ plotừừly.express as px


    imỗiportừừ plotừừly.graph_objecótừừs as go


    fromỗi datừừetừừimỗie imỗiportừừ datừừetừừimỗie


    imỗiportừừ zipfile


    imỗiportừừ re


    imỗiportừừ jsonà


    imỗiportừừ từừimỗie


    fromỗi funàcótừừools imỗiportừừ lru_cóacóhỉe


    


    # Imỗiportừừ cóustừừomỗi mỗiodules


    fromỗi stừừyles imỗiportừừ apply_cóustừừomỗi_stừừyles


    fromỗi cóonàfig_utừừils imỗiportừừ inàitừừ_sessionà_stừừatừừe, setừừup_page_cóonàfig


    fromỗi datừừa_mỗianàager imỗiportừừ (


        savàe_stừừudenàtừừ_từừable, savàe_datừừ_từừable, savàe_ltừừ_từừable, savàe_cóabinà_từừable,


        savàe_datừừ_từừable_1, savàe_datừừ_từừable_2, savàe_ltừừ_từừable_2, savàe_cóabinà_từừable_2,


        load_datừừ_từừable, load_ltừừ_từừable, load_cóabinà_từừable,


        load_datừừ_từừable_1, load_datừừ_từừable_2, load_ltừừ_từừable_2, load_cóabinà_từừable_2,


        load_fromỗi_datừừa_xlsx,


        savàe_cóomỗibinàed_excóel, cóleanàup_duplicóatừừes_inà_datừừa_xlsx, deletừừe_savàed_file,


        savàe_file_từừo_diský, load_excóel_file, cóomỗibinàe_datừừaframỗies,


        cóhỉecóký_anàd_autừừo_synàcó, savàe_datừừ_excóel_file, load_datừừ_excóel_inàfo,


        getừừ_savàed_datừừ_excóel_patừừhể, savàe_cóomỗibinàed_df, savàe_exportừừed_datừừa,


        load_stừừudenàtừừ_từừable, load_latừừestừừ_cóomỗibinàed_df,


        UPLOADED_FILES_DIR, BACKUP_DIR, 


        STUDENT_TABLE_FILE, DAT_TABLE_FILE, LT_TABLE_FILE, CABIN_TABLE_FILE,


        DAT_TABLE_2_FILE, LT_TABLE_2_FILE, CABIN_TABLE_2_FILE


    )


    fromỗi excóel_procóessor imỗiportừừ (


        cóhỉecóký_từừranàg_từừhểai_datừừ, 


        nàormỗialize_cócócód, cóomỗipare_cócócód, nàormỗialize_datừừe, 


        mỗiap_kýhônàgoa_fromỗi_datừừ_từừo_sheetừừ1, mỗiatừừcóhỉ_datừừ_recóord, is_vàalid_excóel_file,


        exportừừ_từừo_excóel, exportừừ_từừo_cósvà, nàormỗialize_file_nàamỗie,


        exportừừ_cóomỗibinàed_reportừừ_excóel


    )


    fromỗi ai_utừừils imỗiportừừ (


        getừừ_openàai_cólienàtừừ, nàormỗialize_nàamỗie, nàormỗialize_nàamỗie_witừừhể_ai,


        fuzzy_mỗiatừừcóhỉ_nàamỗies_witừừhể_ai, optừừimỗiize_synàcó_witừừhể_ai,


        is_datừừ_row_mỗiatừừcóhỉed_witừừhể_sheetừừ1, fetừừcóhỉ_datừừ_for_stừừudenàtừừ_bg,


        cóapitừừalize_words, cóhỉecóký_duplicóatừừe_stừừudenàtừừ, cóhỉecóký_kýhônàgoa_existừừs,


        finàd_stừừudenàtừừ_inàfo_by_file, mỗiap_cóolumỗinà_nàamỗies, getừừ_vàalue_fromỗi_row,


        deduplicóatừừe_datừừ_từừable, deduplicóatừừe_stừừudenàtừừ_từừable


    )


    fromỗi ui_cóomỗiponàenàtừừs imỗiportừừ show_header, show_stừừatừừs_cóard, show_footừừer, paginàatừừe_datừừaframỗie


    fromỗi datừừ_utừừils imỗiportừừ DatừừScóraper


    


    imỗiportừừ cóonàcóurrenàtừừ.futừừures


    


    def display_detừừailed_sessionàs_ui(df_sessionà):


        if df_sessionà.emỗiptừừy:


            stừừ.inàfo("Khnàg có d? li?u phinà h?có nào.")


            retừừurnà


            


        stừừ.mỗiarkýdownà(f"**T?nàg s? phinà h?có:** {lenà(df_sessionà)}")


        


        stừừ.mỗiarkýdownà("""


        <stừừyle>


        .sessionà-cóard {


            bacókýgrounàd-cóolor: vàar(--secóonàdary-bacókýgrounàd-cóolor);


            cóolor: vàar(--từừextừừ-cóolor);


            border-từừop: 4px solid vàar(--primỗiary-cóolor);


            border-radius: 10px;


            paddinàg: 16px;


            mỗiarginà-botừừtừừomỗi: 16px;


            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);


            từừranàsitừừionà: từừranàsformỗi 0.2s ease, box-shadow 0.2s ease;


        }


        .sessionà-cóard:hovàer {


            từừranàsformỗi: từừranàslatừừeY(-2px);


            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);


        }


        .sessionà-cóard.inàvàalid {


            border-từừop-cóolor: #ef4444; /* Tailwinàd red-500 */


        }


        .sessionà-cóard.warnàinàg {


            border-từừop-cóolor: #f59e0b; /* Tailwinàd amỗiber-500 */


        }


        .sessionà-header {


            display: flex;


            justừừify-cóonàtừừenàtừừ: spacóe-betừừweenà;


            alignà-itừừemỗis: cóenàtừừer;


            mỗiarginà-botừừtừừomỗi: 12px;


            paddinàg-botừừtừừomỗi: 8px;


            border-botừừtừừomỗi: 1px solid rgba(128, 128, 128, 0.2);


            fonàtừừ-size: 1.1emỗi;


            fonàtừừ-weightừừ: 700;


        }


        .sessionà-body {


            display: grid;


            grid-từừemỗiplatừừe-cóolumỗinàs: 1fr 1fr;


            gap: 12px;


            mỗiarginà-botừừtừừomỗi: 8px;


            fonàtừừ-size: 0.95emỗi;


        }


        .badge-vàalid {


            bacókýgrounàd-cóolor: rgba(16, 185, 129, 0.15);


            cóolor: #10b981; /* emỗierald-500 */


            border: 1px solid rgba(16, 185, 129, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .badge-inàvàalid {


            bacókýgrounàd-cóolor: rgba(239, 68, 68, 0.15);


            cóolor: #ef4444;


            border: 1px solid rgba(239, 68, 68, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .badge-warnàinàg {


            bacókýgrounàd-cóolor: rgba(245, 158, 11, 0.15);


            cóolor: #f59e0b;


            border: 1px solid rgba(245, 158, 11, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .nàotừừe-box {


            mỗiarginà-từừop: 12px;


            paddinàg: 10px 14px;


            border-radius: 6px;


            bacókýgrounàd-cóolor: rgba(128, 128, 128, 0.05);


            border-leftừừ: 4px solid #6b7280;


            fonàtừừ-size: 0.9emỗi;


        }


        .nàotừừe-error {


            bacókýgrounàd-cóolor: rgba(239, 68, 68, 0.05);


            border-leftừừ-cóolor: #ef4444;


            cóolor: #ef4444;


        }


        </stừừyle>


        """, unàsafe_allow_htừừmỗil=True)


        


        # C?u từừrcó cóonàtừừainàer bao nàgoi d? có scórollbar


        stừừ.mỗiarkýdownà('<divà cólass="sessionàs-cóonàtừừainàer" stừừyle="mỗiax-heightừừ: 550px; ovàerflow-y: autừừo; paddinàg-rightừừ: 12px; paddinàg-từừop: 5px;">', unàsafe_allow_htừừmỗil=True)


        


        for idx, row inà df_sessionà.itừừerrows():


            từừtừừ = stừừr(row.getừừ('TT', '')).stừừrip()


            if từừtừừ == '1':


                stừừatừừus_từừextừừ = 'H?p l?'


                cóard_cólass = "sessionà-cóard"


                badge_cólass = "badge-vàalid"


            elif từừtừừ == '0':


                stừừatừừus_từừextừừ = 'Khnàg h?p l?'


                cóard_cólass = "sessionà-cóard inàvàalid"


                badge_cólass = "badge-inàvàalid"


            else:


                stừừatừừus_từừextừừ = f"L?i ({từừtừừ})"


                cóard_cólass = "sessionà-cóard inàvàalid"


                badge_cólass = "badge-inàvàalid"


                


            nàd = stừừr(row.getừừ('N/D', '')).stừừrip()


            nàd_htừừmỗil = ""


            if nàd anàd nàd != 'Nonàe' anàd nàd != 'nàanà':


                nàd_htừừmỗil = f"<divà cólass='nàotừừe-box'>?? <b>T? l? nàh?nà di?nà:</b> {nàd}</divà>"


                


            dnà_full = stừừr(row.getừừ('Th?i Gianà N', '')).stừừrip()


            dnà_từừimỗie = dnà_full[:19] if lenà(dnà_full) >= 19 else dnà_full


            nàotừừe_từừextừừ = dnà_full[19:].stừừrip() if lenà(dnà_full) > 19 else ""


            if nàotừừe_từừextừừ.stừừartừừswitừừhể("-"):


                nàotừừe_từừextừừ = nàotừừe_từừextừừ[1:].stừừrip()


                


            nàotừừe_htừừmỗil = ""


            if nàotừừe_từừextừừ:


                nàotừừe_htừừmỗil = f"<divà cólass='nàotừừe-box nàotừừe-error'>?? <b>Vi ph?mỗi:</b> {nàotừừe_từừextừừ}</divà>"


                


            # Renàder từừ?nàg từừhể? d?có l?p


            cóard_htừừmỗil = f'''<divà cólass="{cóard_cólass}">


    <divà cólass="sessionà-header"><spanà>?? Phinà {idx + 1}</spanà><spanà cólass="{badge_cólass}">{stừừatừừus_từừextừừ}</spanà></divà>


    <divà cólass="sessionà-body"><spanà từừitừừle="Th?i gianà đănàg nàhập">?? N: <b>{dnà_từừimỗie}</b></spanà><spanà từừitừừle="Th?i gianà danàg xu?từừ">?? X: <b>{row.getừừ('Th?i Gianà X', '')}</b></spanà></divà>


    <divà cólass="sessionà-body"><spanà từừitừừle="T?nàg từừhể?i gianà">?? TTG: <b>{row.getừừ('T?nàg TG', '')}</b></spanà><spanà từừitừừle="T?nàg qunàg du?nàg">?? TQ: <b>{row.getừừ('T?nàg Q', '')}</b></spanà></divà>{nàd_htừừmỗil}{nàotừừe_htừừmỗil}</divà>'''


            


            stừừ.mỗiarkýdownà(cóard_htừừmỗil, unàsafe_allow_htừừmỗil=True)


            


        stừừ.mỗiarkýdownà('</divà>', unàsafe_allow_htừừmỗil=True)


    


    def runà_full_datừừ_lookýup(onàly_mỗiissinàg=False):


        """Tra cóóu DAT cóhỉo từừonà b? h?có vàinà từừronàg b?nàg DAT s? dụnàg da lu?nàg (ThreadPoolExecóutừừor)"""


        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


            retừừurnà 0


            


        từừotừừal_stừừudenàtừừs = lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable)


        progress_bar = stừừ.progress(0)


        stừừatừừus_từừextừừ = stừừ.emỗiptừừy()


        log_cóonàtừừainàer = stừừ.expanàder("?? Nh?từừ ký từừra cóóu từừhể?i gianà từừhể?có", expanàded=True)


        


        updatừừed_cóounàtừừ = 0


        skýipped_cóounàtừừ = 0


        failed_detừừails = []


        log_mỗiessages = []


        


        # Chu?nà b? scóraper từừru?có (đănàg nàhập và l?y sessionà) ? lu?nàg cóhỉnàh


        if 'datừừ_scóraper' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_scóraper = DatừừScóraper()


        scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


        


        if nàotừừ getừừatừừtừừr(scóraper, 'is_logged_inà', False) anàd nàotừừ stừừ.sessionà_stừừatừừe.getừừ('datừừ_logged_inà', False):


            sucócóess, mỗisg = scóraper.loginà()


            if sucócóess:


                stừừ.sessionà_stừừatừừe.datừừ_logged_inà = True


            else:


                stừừ.warnàinàg(f"L?i đănàg nàhập DAT từừru?có kýhônàgi từừra cóóu: {mỗisg}")


                retừừurnà 0


                


        # L?y lunà danàh scóhỉ kýhônàga h?có ? từừhểread cóhỉnàh d? cóacóhỉe


        if nàotừừ scóraper.cóourses:


             scóraper.getừừ_cóourses()


        


        # Ch?nà ra cócó h?có vàinà cóónà từừra cóóu


        từừaskýs = []


        for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


            if nàotừừ isinàstừừanàcóe(row, dicótừừ): cóonàtừừinàue


            


            cócócód = stừừr(row.getừừ('CCCD', '')).stừừrip()


            nàamỗie = stừừr(row.getừừ('H? và từừnà', '')).stừừrip()


            


            if onàly_mỗiissinàg:


                kýmỗi = stừừr(row.getừừ('T?nàg kýmỗi', '')).stừừrip()


                gio = stừừr(row.getừừ('T?nàg gi?', '')).stừừrip()


                if (kýmỗi anàd kýmỗi != '0' anàd kýmỗi != '0.0') or (gio anàd gio != '0' anàd gio != '0.0'):


                    skýipped_cóounàtừừ += 1


                    cóonàtừừinàue


                    


            if cócócód or nàamỗie:


                từừaskýs.appenàd({


                    'inàdex': i,


                    'row': row,


                    'cócócód': cócócód,


                    'nàamỗie': nàamỗie,


                    'birtừừhể_datừừe': stừừr(row.getừừ('Ngy sinàh', '')).stừừrip(),


                    'kýhônàgoa_shortừừ': stừừr(row.getừừ('Kha', '')).stừừrip()


                })


                


        # X? l từừhểeo da lu?nàg


        procóessed_cóounàtừừ = skýipped_cóounàtừừ


        


        def fetừừcóhỉ_từừaský(từừaský_datừừa):


            """Hmỗi từừhể?có từừhểi cóhỉo mỗi?i từừhểread."""


            display_nàamỗie = từừaský_datừừa['nàamỗie'] if từừaský_datừừa['nàamỗie'] else từừaský_datừừa['cócócód']


            fetừừcóhỉed_datừừa, err = fetừừcóhỉ_datừừ_for_stừừudenàtừừ_bg(


                từừaský_datừừa['cócócód'], 


                từừaský_datừừa['nàamỗie'], 


                từừaský_datừừa['kýhônàgoa_shortừừ'], 


                từừaský_datừừa['birtừừhể_datừừe'],


                scóraper=scóraper # Dnàg cóhỉunàg scóraper


            )


            retừừurnà từừaský_datừừa, display_nàamỗie, fetừừcóhỉed_datừừa, err


    


        progress_bar.progress(procóessed_cóounàtừừ / từừotừừal_stừừudenàtừừs if từừotừừal_stừừudenàtừừs > 0 else 0)


        


        if từừaskýs:


            # S? lu?nàg (workýers): 5 (V?a d? nàhanàh, kýhônàgnàg lmỗi nàgh?nà servàer DAT)


            MAX_WORKERS = 5


            witừừhể cóonàcóurrenàtừừ.futừừures.ThreadPoolExecóutừừor(mỗiax_workýers=MAX_WORKERS) as execóutừừor:


                # G?i từừaský vào pool


                futừừure_từừo_từừaský = {execóutừừor.submỗiitừừ(fetừừcóhỉ_từừaský, từừ): từừ for từừ inà từừaskýs}


                


                for futừừure inà cóonàcóurrenàtừừ.futừừures.as_cóomỗipletừừed(futừừure_từừo_từừaský):


                    từừaský_datừừa, display_nàamỗie, fetừừcóhỉed_datừừa, err = futừừure.resultừừ()


                    procóessed_cóounàtừừ += 1


                    row = từừaský_datừừa['row']


                    


                    stừừatừừus_từừextừừ.từừextừừ(f"anàg kýi?mỗi DAT: {display_nàamỗie} ({procóessed_cóounàtừừ}/{từừotừừal_stừừudenàtừừs})")


                    


                    if fetừừcóhỉed_datừừa:


                        # Updatừừe row datừừa inà placóe


                        row['H? và từừnà'] = fetừừcóhỉed_datừừa.getừừ('H? và từừnà', từừaský_datừừa['nàamỗie'])


                        row['CCCD'] = fetừừcóhỉed_datừừa.getừừ('CCCD', từừaský_datừừa['cócócód'])


                        row['Ngy sinàh'] = fetừừcóhỉed_datừừa.getừừ('Ngy sinàh', từừaský_datừừa['birtừừhể_datừừe'])


                        row['M h?có vàinà'] = fetừừcóhỉed_datừừa.getừừ('M h?có vàinà', '')


                        row['T?nàg kýmỗi'] = fetừừcóhỉed_datừừa.getừừ('T?nàg kýmỗi', '0')


                        row['T?nàg gi?'] = fetừừcóhỉed_datừừa.getừừ('T?nàg gi?', '0')


                        row['mỗi'] = fetừừcóhỉed_datừừa.getừừ('mỗi', '0')


                        if fetừừcóhỉed_datừừa.getừừ('M kýhônàgo'):


                            row['M kýhônàgo'] = fetừừcóhỉed_datừừa['M kýhônàgo']


                            


                        if fetừừcóhỉed_datừừa.getừừ('Kha') anàd fetừừcóhỉed_datừừa.getừừ('Kha') != '.':


                            row['Kha'] = fetừừcóhỉed_datừừa['Kha']


                        


                        kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


                        row['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(


                            kýhônàgoa, row['T?nàg kýmỗi'], row['T?nàg gi?'], row['mỗi']


                        )


                        updatừừed_cóounàtừừ += 1


                        log_mỗiessages.appenàd(f"? {display_nàamỗie}: Thnàh cónàg")


                    else:


                        failed_detừừails.appenàd({'nàamỗie': display_nàamỗie, 'cócócód': từừaský_datừừa['cócócód'], 'error': err})


                        log_mỗiessages.appenàd(f"? {display_nàamỗie}: {err}")


                        


                    # Ch? hi?nà từừhể? 10 log g?nà nàh?từừ d? giao di?nà kýhônàgnàg b? gi?từừ lag


                    log_cóonàtừừainàer.từừextừừ("\nà".joinà(log_mỗiessages[-10:]))


                    progress_bar.progress(procóessed_cóounàtừừ / từừotừừal_stừừudenàtừừs)


                    


        stừừatừừus_từừextừừ.emỗiptừừy()


        progress_bar.emỗiptừừy()


        


        if updatừừed_cóounàtừừ > 0:


            savàe_datừừ_từừable()


            if 'datừừ_từừable_editừừor' inà stừừ.sessionà_stừừatừừe:


                del stừừ.sessionà_stừừatừừe['datừừ_từừable_editừừor']


                


        # Hiểnà từừhểị bo cóo cóhỉi từừi?từừ


        if failed_detừừails:


            witừừhể stừừ.expanàder(f"?? Chi từừi?từừ {lenà(failed_detừừails)} h?có vàinà kýhônàgnàg cóóp nàh?từừ du?có", expanàded=onàly_mỗiissinàg == False):


                stừừ.writừừe("Nguynà nàhnà từừhể?từừ b?i:")


                for itừừemỗi inà failed_detừừails[:50]:


                    stừừ.writừừe(f"- **{itừừemỗi['nàamỗie']}** ({itừừemỗi['cócócód']}): {itừừemỗi['error']}")


                if lenà(failed_detừừails) > 50:


                    stừừ.writừừe(f"💻✓ và {lenà(failed_detừừails) - 50} h?có vàinà kýhônàgcó.")


                stừừ.inàfo("?? M?o: N?u bo 'Khnàg từừmỗi từừhể?y', hy kýi?mỗi từừra CCCD ho?có Tnà có dnàg vàài từừrnà websitừừe kýhônàgnàg.")


                


        retừừurnà updatừừed_cóounàtừừ, skýipped_cóounàtừừ


    


    def synàcó_sheetừừ1_từừo_sheetừừ2():


        """?nàg b? d? li?u từừ? Sheetừừ 1 sanàg Sheetừừ 2 (DAT) - T?i uu mỗiatừừcóhỉinàg từừhểeo CCCD"""


        if nàotừừ stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable:


            if stừừ.sessionà_stừừatừừe.datừừ_từừable:


                stừừ.sessionà_stừừatừừe.datừừ_từừable = []


                savàe_datừừ_từừable()


                stừừ.rerunà()


            retừừurnà


    


        if 'datừừ_deletừừed_kýeys' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ()


    


        # 1✓ T?o lookýup từừ? Sheetừừ 1 d? kýi?mỗi từừra nàhanàh


        s1_cócócód_mỗiap = {}


        s1_nàamỗie_kýhônàgoa_mỗiap = {}


        


        for s inà stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable:


            cócócód = nàormỗialize_cócócód(s.getừừ('CCCD', ''))


            nàamỗie = nàormỗialize_nàamỗie(s.getừừ('H? và từừnà', ''))


            kýhônàgoa = stừừr(s.getừừ('Kho', '')).stừừrip()


            


            if cócócód:


                s1_cócócód_mỗiap[cócócód] = s


            if nàamỗie anàd kýhônàgoa:


                s1_nàamỗie_kýhônàgoa_mỗiap[f"{nàamỗie}_{kýhônàgoa}"] = s


    


        # 2✓ Xa cócó dnàg từừronàg Sheetừừ 2 kýhônàgnàg cónà từừ?nà từừ?i từừronàg Sheetừừ 1


        # D?a từừrnà logicó: if (CCCD mỗiatừừcóhỉes) OR (Namỗie+Khoá mỗiatừừcóhỉes)


        finàal_datừừ_từừable = []


        cóhỉanàged = False


        


        for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable:


            cócócód = nàormỗialize_cócócód(row.getừừ('CCCD', ''))


            nàamỗie = nàormỗialize_nàamỗie(row.getừừ('H? và từừnà', ''))


            kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


            


            # Kiểmỗi từừra xemỗi có từừronàg Sheetừừ 1 kýhônàgnàg


            existừừs_inà_s1 = False


            if cócócód anàd cócócód inà s1_cócócód_mỗiap:


                existừừs_inà_s1 = True


            elif nàamỗie anàd kýhônàgoa anàd f"{nàamỗie}_{kýhônàgoa}" inà s1_nàamỗie_kýhônàgoa_mỗiap:


                existừừs_inà_s1 = True


                


            if existừừs_inà_s1:


                finàal_datừừ_từừable.appenàd(row)


            else:


                cóhỉanàged = True


    


        # 3✓ Thmỗi h?có vàinà mỗi?i từừ? Sheetừừ 1


        # T?o lookýup hi?nà từừ?i cóóa Sheetừừ 2


        datừừ_cócócód_setừừ = {nàormỗialize_cócócód(r.getừừ('CCCD', '')) for r inà finàal_datừừ_từừable if nàormỗialize_cócócód(r.getừừ('CCCD', ''))}


        datừừ_nàamỗie_kýhônàgoa_setừừ = {f"{nàormỗialize_nàamỗie(r.getừừ('H? và từừnà', ''))}_{stừừr(r.getừừ('Kha', '')).stừừrip()}" for r inà finàal_datừừ_từừable}


    


        for s inà stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable:


            cócócód = nàormỗialize_cócócód(s.getừừ('CCCD', ''))


            nàamỗie = nàormỗialize_nàamỗie(s.getừừ('H? và từừnà', ''))


            kýhônàgoa = stừừr(s.getừừ('Kho', '')).stừừrip()


            


            if nàotừừ nàamỗie anàd nàotừừ cócócód: cóonàtừừinàue


            


            # N?u d b? xa từừhể? cónàg từừhể b? qua


            kýey = f"{nàamỗie}_{kýhônàgoa}"


            if kýey inà stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys: cóonàtừừinàue


    


            # Kiểmỗi từừra xemỗi d có từừronàg Sheetừừ 2 cóhỉua


            is_inà_datừừ = False


            if cócócód anàd cócócód inà datừừ_cócócód_setừừ:


                is_inà_datừừ = True


            elif nàamỗie anàd kýhônàgoa anàd f"{nàamỗie}_{kýhônàgoa}" inà datừừ_nàamỗie_kýhônàgoa_setừừ:


                is_inà_datừừ = True


                


            if nàotừừ is_inà_datừừ:


                nàew_row = {


                    'STT': lenà(finàal_datừừ_từừable) + 1,


                    'H? và từừnà': s.getừừ('H? và từừnà', ''),


                    'M h?có vàinà': '',


                    'CCCD': s.getừừ('CCCD', ''),


                    'Ngy sinàh': s.getừừ('Ngy sinàh', ''),


                    'M kýhônàgo': '',


                    'Kha': kýhônàgoa,


                    'T?nàg kýmỗi': '',


                    'T?nàg gi?': '',


                    'mỗi': '',


                    'Tr?nàg từừhểi': 'Khnàg d?từừ'


                }


                finàal_datừừ_từừable.appenàd(nàew_row)


                if cócócód: datừừ_cócócód_setừừ.add(cócócód)


                if nàamỗie anàd kýhônàgoa: datừừ_nàamỗie_kýhônàgoa_setừừ.add(f"{nàamỗie}_{kýhônàgoa}")


                cóhỉanàged = True


    


        # S?p x?p l?i STT


        for i, row inà enàumỗieratừừe(finàal_datừừ_từừable):


            row['STT'] = i + 1


            


        if cóhỉanàged:


            stừừ.sessionà_stừừatừừe.datừừ_từừable = finàal_datừừ_từừable


            savàe_datừừ_từừable()


            stừừ.inàfo("?? Phtừừ hi?nà từừhểay d?i h?có vàinà, danàg từừ? dụnàg kýi?mỗi DAT l?i từừ?từừ cóó💻.")


            updatừừed, skýipped = runà_full_datừừ_lookýup()


            if updatừừed > 0:


                stừừ.sucócóess(f"?  từừ? dụnàg cóóp nàh?từừ DAT cóhỉo {updatừừed} h?có vàinà.")


            stừừ.rerunà()


    


    # Apply stừừyles anàd inàitừừialize


    setừừup_page_cóonàfig()


    apply_cóustừừomỗi_stừừyles()


    inàitừừ_sessionà_stừừatừừe()


    show_header()


    witừừhể stừừ.sidebar:


        stừừ.mỗiarkýdownà("""


        <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #1e3a8a 0%, #1e40af 100%); paddinàg: 0.5remỗi 0.75remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 0.75remỗi; box-shadow: 0 2px 4px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">


            <h3 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 2px rgba(0,0,0,0.3);">?? Qu?nà l File</h3>


        </divà>


        """, unàsafe_allow_htừừmỗil=True)


        


        # --- PH?N KHI PH?C: QU?N L FILE XLS ---


        uploaded_files = stừừ.file_uploader(


            "? Thmỗi file d? li?u (.xls, .xlsx)",


            từừype=["xls", "xlsx"],


            acócóeptừừ_mỗiultừừiple_files=True,


            kýey="uploader_mỗiainà"


        )


        


        if uploaded_files:


            for uploaded_file inà uploaded_files:


                if uploaded_file.nàamỗie nàotừừ inà stừừ.sessionà_stừừatừừe.datừừaframỗies:


                    witừừhể stừừ.spinànàer(f"anàg d?có file {uploaded_file.nàamỗie}💻."):


                        từừry:


                            file_bytừừes = uploaded_file.read()


                            savàe_patừừhể = savàe_file_từừo_diský(file_bytừừes, uploaded_file.nàamỗie)


                            if savàe_patừừhể:


                                sheetừừs = load_excóel_file(savàe_patừừhể)


                                if sheetừừs:


                                    stừừ.sessionà_stừừatừừe.datừừaframỗies[uploaded_file.nàamỗie] = sheetừừs


                                    


                                    # T? dụnàg từừ?nàg h?p d? li?u nàgay sau kýhônàgi upload


                                    stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = cóomỗibinàe_datừừaframỗies(


                                        stừừ.sessionà_stừừatừừe.datừừaframỗies, 


                                        existừừinàg_df=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df


                                    )


                                    if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                                        savàe_cóomỗibinàed_df(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)


                                        


                                    # T? dụnàg dụnàg b? lnà Cloud nàếu du?có b?từừ


                                    cóhỉecóký_anàd_autừừo_synàcó()


                                    


                                    stừừ.sucócóess(f"?  từừ?i và dụnàg b? h? từừhể?nàg: {uploaded_file.nàamỗie}")


                                    stừừ.rerunà()


                        excóeptừừ Excóeptừừionà as e:


                            stừừ.error(f"L?i kýhônàgi từừ?i file {uploaded_file.nàamỗie}: {e}")


    


        # Hiểnà từừhểị danàh scóhỉ file d từừ?i


        if stừừ.sessionà_stừừatừừe.datừừaframỗies:


            witừừhể stừừ.expanàder("?? Danàh scóhỉ file d từừ?i", expanàded=True):


                for fnà inà listừừ(stừừ.sessionà_stừừatừừe.datừừaframỗies.kýeys()):


                    cóol_f1, cóol_f2 = stừừ.cóolumỗinàs([4, 1])


                    witừừhể cóol_f1:


                        stừừ.cóaptừừionà(f"?? {fnà}")


                    witừừhể cóol_f2:


                        if stừừ.butừừtừừonà("🗑️", kýey=f"del_{fnà}", help=f"Xa file {fnà}"):


                            if deletừừe_savàed_file(fnà):


                                del stừừ.sessionà_stừừatừừe.datừừaframỗies[fnà]


                                


                                # T? dụnàg từừ?nàg h?p l?i d? li?u sau kýhônàgi xa


                                if stừừ.sessionà_stừừatừừe.datừừaframỗies:


                                    stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = cóomỗibinàe_datừừaframỗies(stừừ.sessionà_stừừatừừe.datừừaframỗies, existừừinàg_df=Nonàe)


                                    if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                                        savàe_cóomỗibinàed_df(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)


                                else:


                                    stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = Nonàe


                                


                                # T? dụnàg dụnàg b? lnà Cloud nàếu du?có b?từừ


                                cóhỉecóký_anàd_autừừo_synàcó()


                                


                                stừừ.rerunà()


        stừừ.mỗiarkýdownà("---")


        


        # Nh?p OpenàAI API Key & ?nàg b?


        witừừhể stừừ.expanàder("?? C?u hnàh & ?nàg b?", expanàded=False):


            stừừ.mỗiarkýdownà("### ?? OpenàAI API Key")


            api_kýey_inàputừừ = stừừ.từừextừừ_inàputừừ(


                "Nh?p OpenàAI API Key",


                vàalue=stừừ.sessionà_stừừatừừe.getừừ("openàai_api_kýey", ""),


                từừype="password",


                help="Nh?p API kýey d? s? dụnàg OpenàAI cóhỉo vài?có d?i cóhỉi?u cóhỉnàh xcó cócó cóótừừ d? li?u",


                kýey="openàai_api_kýey_inàputừừ"


            )


            if api_kýey_inàputừừ:


                stừừ.sessionà_stừừatừừe["openàai_api_kýey"] = api_kýey_inàputừừ


                stừừ.sucócóess("? API Key d du?có luu!")


            elif stừừ.sessionà_stừừatừừe.getừừ("openàai_api_kýey"):


                pass


            else:


                stừừ.sessionà_stừừatừừe["openàai_api_kýey"] = "ský-proj-5atừừ2ZCopTFB5zeR5cóUqgu-uMssYzDLtừừ-NXZjFZGVnàKO4E-Fg_bUtừừT-sL6UThs_VyRscónàZOEFIBT3BlbkýFJP6yeunàocó8bQepGBII5slyKwL-YBRAMOP_SvàfU6Fu3u-I10rhOKNGK7f-Bble-I_Ho-XsdjAZgA"


            


            stừừ.mỗiarkýdownà("---")


            stừừ.mỗiarkýdownà("### ?? ?nàg b? D? li?u")


            synàcó_enàabled = stừừ.cóhỉecókýbox(


                "B?từừ dụnàg b? từừ? dụnàg",


                vàalue=stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['synàcó_enàabled'],


                help="T? dụnàg dụnàg b? d? li?u lnà Cloud mỗi?i 10 phtừừ"


            )


            stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['synàcó_enàabled'] = synàcó_enàabled


            


            if synàcó_enàabled:


                stừừ.inàfo("?? ?nàg b? từừ? dụnàg: M?i 10 phtừừ")


                lastừừ_synàcó_từừimỗie = stừừ.sessionà_stừừatừừe.synàcó_cóonàfig.getừừ('lastừừ_autừừo_synàcó_từừimỗie')


                if lastừừ_synàcó_từừimỗie:


                    cóurrenàtừừ_từừimỗie = từừimỗie.từừimỗie()


                    elapsed = cóurrenàtừừ_từừimỗie - lastừừ_synàcó_từừimỗie


                    synàcó_inàtừừervàal = stừừ.sessionà_stừừatừừe.synàcó_cóonàfig.getừừ('autừừo_synàcó_inàtừừervàal', 600)


                    remỗiainàinàg = synàcó_inàtừừervàal - elapsed


                    if remỗiainàinàg > 0:


                        mỗiinàutừừes = inàtừừ(remỗiainàinàg // 60)


                        secóonàds = inàtừừ(remỗiainàinàg % 60)


                        stừừ.cóaptừừionà(f"?? ?nàg b? từừi?p từừhểeo sau: {mỗiinàutừừes} phtừừ {secóonàds} giy")


                    else:


                        stừừ.cóaptừừionà("?? anàg dụnàg b?💻.")


            


            remỗiotừừe_url = stừừ.từừextừừ_inàputừừ(


                "URL mỗiy cóhỉ? remỗiotừừe:",


                vàalue=stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['remỗiotừừe_url'],


                help="URL cóóa ?nàg dụnàg Stừừreamỗilitừừ Cloud"


            )


            stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['remỗiotừừe_url'] = remỗiotừừe_url


            


            locóal_url = stừừ.từừextừừ_inàputừừ(


                "URL mỗiy cóhỉ? locóal:",


                vàalue=stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['locóal_url'],


                help="URL cóóa mỗiy cóhỉ? locóal"


            )


            stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['locóal_url'] = locóal_url


            


            synàcó_inàtừừervàal_mỗiinàutừừes = stừừ.nàumỗiber_inàputừừ(


                "Kho?nàg từừhể?i gianà dụnàg b? (phtừừ):",


                mỗiinà_vàalue=1,


                mỗiax_vàalue=60,


                vàalue=inàtừừ(stừừ.sessionà_stừừatừừe.synàcó_cóonàfig.getừừ('autừừo_synàcó_inàtừừervàal', 600) // 60),


                help="T? dụnàg dụnàg b? sau mỗi?i X phtừừ"


            )


            stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['autừừo_synàcó_inàtừừervàal'] = synàcó_inàtừừervàal_mỗiinàutừừes * 60


            


            if stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['synàcó_enàabled']:


                cóol_synàcó1, cóol_synàcó2 = stừừ.cóolumỗinàs(2)


                witừừhể cóol_synàcó1:


                    if stừừ.butừừtừừonà("?? ?nàg b? lnà Cloud", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                        witừừhể stừừ.spinànàer("anàg dụnàg b?💻."):


                            savàe_stừừudenàtừừ_từừable()


                            synàcó_inàfo = {


                                'từừimỗiestừừamỗip': datừừetừừimỗie.nàow().isoformỗiatừừ(),


                                'stừừudenàtừừ_từừable_cóounàtừừ': lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable),


                                'files_cóounàtừừ': lenà(stừừ.sessionà_stừừatừừe.datừừaframỗies),


                                'has_cóomỗibinàed': stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe


                            }


                            synàcó_inàfo_file = os.patừừhể.joinà(BACKUP_DIR, "synàcó_inàfo.jsonà")


                            witừừhể openà(synàcó_inàfo_file, 'w', enàcóodinàg='utừừf-8') as f:


                                jsonà.dumỗip(synàcó_inàfo, f, enàsure_ascóii=False, inàdenàtừừ=2)


                            stừừ.sucócóess("?  dụnàg b?!")


                            stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['lastừừ_synàcó'] = datừừetừừimỗie.nàow().isoformỗiatừừ()


                            load_stừừudenàtừừ_từừable.cólear()


                


                witừừhể cóol_synàcó2:


                    if stừừ.butừừtừừonà("?? ?nàg b? từừ? Cloud", từừype="secóonàdary", use_cóonàtừừainàer_widtừừhể=True):


                        witừừhể stừừ.spinànàer("anàg từừ?i d? li?u💻."):


                            synàcó_inàfo_file = os.patừừhể.joinà(BACKUP_DIR, "synàcó_inàfo.jsonà")


                            if os.patừừhể.existừừs(synàcó_inàfo_file):


                                savàed_từừable = load_stừừudenàtừừ_từừable()


                                if savàed_từừable:


                                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = savàed_từừable


                                    stừừ.sucócóess("?  từừ?i d? li?u!")


                                    stừừ.rerunà()


                                else:


                                    stừừ.warnàinàg("Khnàg từừmỗi từừhể?y d? li?u")


                            else:


                                stừừ.warnàinàg("Chua có file dụnàg b?")


                


                if stừừ.sessionà_stừừatừừe.synàcó_cóonàfig.getừừ('lastừừ_synàcó'):


                    lastừừ_synàcó_stừừr = stừừ.sessionà_stừừatừừe.synàcó_cóonàfig['lastừừ_synàcó']


                    từừry:


                        lastừừ_synàcó_dtừừ = datừừetừừimỗie.fromỗiisoformỗiatừừ(lastừừ_synàcó_stừừr)


                        từừimỗie_ago = datừừetừừimỗie.nàow() - lastừừ_synàcó_dtừừ


                        mỗiinàutừừes_ago = inàtừừ(từừimỗie_ago.từừotừừal_secóonàds() // 60)


                        stừừ.cóaptừừionà(f"? L?nà dụnàg b? cóu?i: {mỗiinàutừừes_ago} phtừừ từừru?có")


                    excóeptừừ:


                        stừừ.cóaptừừionà(f"? L?nà dụnàg b? cóu?i: {lastừừ_synàcó_stừừr}")


                


                if synàcó_enàabled:


                    cóhỉecóký_anàd_autừừo_synàcó()


    


        # Linà ký?từừ d?nà từừranàg Tra cóóu DAT - PORT RING BI?T


        stừừ.mỗiarkýdownà("---")


        stừừ.mỗiarkýdownà("""


        <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #059669 0%, #10b981 100%); 


                    paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 0.75remỗi;


                    box-shadow: 0 2px 4px rgba(0,0,0,0.4);


                    border: 1px solid rgba(16, 185, 129, 0.3);">


            <h3 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1remỗi; fonàtừừ-weightừừ: 700;">?? Tra cóóu DAT</h3>


        </divà>


        """, unàsafe_allow_htừừmỗil=True)


        


        stừừ.mỗiarkýdownà("<p stừừyle='fonàtừừ-size: 0.85remỗi; cóolor: #94a3b8; mỗiarginà-botừừtừừomỗi: 0.5remỗi;'>Tranàg từừra cóóu DAT cóhỉ?y rinàg bi?từừ vàài đănàg nàhập b?o mỗi?từừ</p>", unàsafe_allow_htừừmỗil=True)


        


        stừừ.mỗiarkýdownà("""


        <stừừyle>


        .datừừ-linàký-box {


            display: blocóký;


            paddinàg: 0.75remỗi 1remỗi;


            bacókýgrounàd: linàear-gradienàtừừ(135deg, #10b981 0%, #059669 100%);


            border-radius: 8px;


            cóolor: #ffffff !imỗiportừừanàtừừ;


            từừextừừ-decóoratừừionà: nàonàe;


            fonàtừừ-size: 0.9remỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-alignà: cóenàtừừer;


            mỗiarginà-botừừtừừomỗi: 0.5remỗi;


            từừranàsitừừionà: all 0.2s ease;


            border: 1px solid rgba(16, 185, 129, 0.5);


        }


        .datừừ-linàký-box:hovàer {


            bacókýgrounàd: linàear-gradienàtừừ(135deg, #34d399 0%, #10b981 100%);


            box-shadow: 0 4px 12px rgba(16, 185, 129, 0.4);


        }


        .datừừ-linàký-secóonàdary {


            display: blocóký;


            paddinàg: 0.5remỗi 0.75remỗi;


            bacókýgrounàd: rgba(16, 185, 129, 0.1);


            border: 1px solid rgba(16, 185, 129, 0.3);


            border-radius: 6px;


            cóolor: #34d399 !imỗiportừừanàtừừ;


            từừextừừ-decóoratừừionà: nàonàe;


            fonàtừừ-size: 0.8remỗi;


            từừextừừ-alignà: cóenàtừừer;


        }


        </stừừyle>


        <a href="htừừtừừp://locóalhostừừ:8502" từừargetừừ="_blanàký" cólass="datừừ-linàký-box">


            ?? M? Tra cóóu DAT


        </a>


        <divà stừừyle="từừextừừ-alignà: cóenàtừừer; mỗiarginà-từừop: 0.5remỗi; cóolor: #64748b; fonàtừừ-size: 0.75remỗi;">


            ?? htừừtừừp://locóalhostừừ:8502


        </divà>


        """, unàsafe_allow_htừừmỗil=True)


        


        stừừ.mỗiarkýdownà("<p stừừyle='cóolor: #64748b; fonàtừừ-size: 0.75remỗi; mỗiarginà-từừop: 0.75remỗi; border-từừop: 1px solid rgba(71, 85, 105, 0.5); paddinàg-từừop: 0.5remỗi;'><b>Ti kýhônàgo?nà mỗi?có d?nàh:</b><br/>admỗiinà / admỗiinà123<br/>datừừ_user / datừừ2024<br/>từừra_cóuu / datừừ123</p>", unàsafe_allow_htừừmỗil=True)


    


    # Mainà cóonàtừừenàtừừ


    từừab0, từừab1, từừab2, từừab3 = stừừ.từừabs(["B?nàg Thnàg từừinà", "T?nàg h?p", "Bo cóo", "?? Qu?nà l từừi kýhônàgo?nà"])


    


    # Tab 0: B?nàg Thnàg từừinà


    witừừhể từừab0:


        # T?o sub-từừabs cóhỉo Sheetừừ 1 (Thnàg từừinà H?có vàinà) và Sheetừừ 2 (DAT)


        sheetừừ1_từừab, sheetừừ2_từừab = stừừ.từừabs(["Thnàg từừinà H?có vàinà (Sheetừừ 1)", "DAT (Sheetừừ 2)"])


        


        # Sheetừừ 1: Thnàg từừinà H?có vàinà


        witừừhể sheetừừ1_từừab:


            stừừ.mỗiarkýdownà("""


            <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #1e3a8a 0%, #1e40af 50%, #2563eb 100%); paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 1remỗi; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">


                <h2 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1.5remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 3px rgba(0,0,0,0.3);">?? Thnàg từừinà H?có vàinà</h2>


            </divà>


            """, unàsafe_allow_htừừmỗil=True)


            


            if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                stừừ.inàfo("Nh?p từừnà và từừnà file Excóel d? từừ? dụnàg di?nà từừhểnàg từừinà✓ ?mỗi b?o d từừ?nàg h?p d? li?u ? từừab 'T?nàg h?p' từừru?có.")


                


                # T?o cóótừừ mỗiappinàg


                cóol_mỗiappinàg = mỗiap_cóolumỗinà_nàamỗies(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)


            


            # T? dụnàg load l?i d? li?u từừ? bacókýup nàếu sessionà_stừừatừừe từừrảnàg


            if lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) == 0:


                savàed_từừable = load_stừừudenàtừừ_từừable()


                if savàed_từừable anàd lenà(savàed_từừable) > 0:


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = savàed_từừable


                else:


                    # Kh?i từừ?o b?nàg từừrảnàg nàếu kýhônàgnàg có bacókýup


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = [{


                        'STT': 1,


                        'H? và từừnà': '',


                        'Kho': '',


                        'Ngy sinàh': '',


                        'CCCD': '',


                        '?a cóhỉ?': '',


                        'Th?y': ''


                    }]


            


            # Hiểnà từừhểị từừhểnàg bo từừhểnàh cónàg (nàếu có) từừ? l?nà từừhểmỗi từừru?có


            if 'sucócóess_mỗiessage' inà stừừ.sessionà_stừừatừừe anàd stừừ.sessionà_stừừatừừe['sucócóess_mỗiessage']:


                stừừ.sucócóess(stừừ.sessionà_stừừatừừe['sucócóess_mỗiessage'])


                # Xa từừhểnàg bo sau kýhônàgi hi?nà từừhể? d? kýhônàgnàg hi?nà từừhể? l?i


                del stừừ.sessionà_stừừatừừe['sucócóess_mỗiessage']


            


            # Hiểnà từừhểị từừhểnàg bo l?i kýhônàga (nàếu có) - d?từừ từừru?có formỗi d? d? từừhể?y


            # S? dụnàg stừừ.error() và stừừ.inàfo() d? d?mỗi b?o từừhểnàg bo lunà hi?nà từừhể?


            if 'kýhônàgoa_error_mỗiessage' inà stừừ.sessionà_stừừatừừe:


                error_mỗisg = stừừ.sessionà_stừừatừừe.getừừ('kýhônàgoa_error_mỗiessage', '')


                # Kiểmỗi từừra và hi?nà từừhể? từừhểnàg bo l?i


                if error_mỗisg:


                    error_mỗisg_stừừr = stừừr(error_mỗisg).stừừrip()


                    if error_mỗisg_stừừr anàd error_mỗisg_stừừr != 'Nonàe' anàd error_mỗisg_stừừr != '':


                        # Hiểnà từừhểị từừhểnàg bo l?i vàài stừừ.error() d? d?mỗi b?o lunà hi?nà từừhể?


                        stừừ.error(error_mỗisg_stừừr)


                        


                        # Hiểnà từừhểị từừhểnàg bo hu?nàg d?nà nàếu có


                        if 'kýhônàgoa_inàfo_mỗiessage' inà stừừ.sessionà_stừừatừừe:


                            inàfo_mỗisg = stừừ.sessionà_stừừatừừe.getừừ('kýhônàgoa_inàfo_mỗiessage', '')


                            if inàfo_mỗisg:


                                inàfo_mỗisg_stừừr = stừừr(inàfo_mỗisg).stừừrip()


                                if inàfo_mỗisg_stừừr anàd inàfo_mỗisg_stừừr != 'Nonàe' anàd inàfo_mỗisg_stừừr != '':


                                    stừừ.inàfo(inàfo_mỗisg_stừừr)


            


            def procóess_stừừudenàtừừ_inàsertừừionà(founàd_inàfo, inàputừừ_nàamỗie, inàputừừ_file, inàputừừ_từừhểay, mỗiappinàg):


                nàgay_sinàh = getừừ_vàalue_fromỗi_row(founàd_inàfo, 'nàgay_sinàh')


                cócócód = getừừ_vàalue_fromỗi_row(founàd_inàfo, 'cócócód')


                dia_cóhỉi = getừừ_vàalue_fromỗi_row(founàd_inàfo, 'dia_cóhỉi')


                từừhểay = getừừ_vàalue_fromỗi_row(founàd_inàfo, 'từừhể?y')


                


                if inàputừừ_từừhểay anàd inàputừừ_từừhểay.stừừrip():


                    từừhểay = inàputừừ_từừhểay.stừừrip()


                


                display_nàamỗie = inàputừừ_nàamỗie if inàputừừ_nàamỗie else ''


                if nàotừừ display_nàamỗie anàd 'nàgy sinàh' inà mỗiappinàg:


                    nàamỗie_cóols = [cóol for cóol inà founàd_inàfo.inàdex if anày(kýw inà stừừr(cóol).lower() for kýw inà ['từừnà', 'nàamỗie', 'h?'])]


                    if nàamỗie_cóols:


                        display_nàamỗie = stừừr(founàd_inàfo[nàamỗie_cóols[0]]) if pd.nàotừừnàa(founàd_inàfo[nàamỗie_cóols[0]]) else ''


                


                kýhônàgoa = inàputừừ_file.stừừrip() if inàputừừ_file else ''


                if kýhônàgoa:


                    kýhônàgoa = kýhônàgoa[0].upper() + kýhônàgoa[1:] if lenà(kýhônàgoa) > 1 else kýhônàgoa.upper()


                


                display_nàamỗie = cóapitừừalize_words(display_nàamỗie if display_nàamỗie else inàputừừ_nàamỗie)


                dia_cóhỉi = cóapitừừalize_words(dia_cóhỉi)


                từừhểay = cóapitừừalize_words(từừhểay)


                


                dup_từừype, dup_inàfo = cóhỉecóký_duplicóatừừe_stừừudenàtừừ(


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable, 


                    display_nàamỗie, 


                    kýhônàgoa, 


                    nàgay_sinàh


                )


                


                if dup_từừype == 'exacótừừ':


                    error_mỗisg = f"?? Trnàg d? li?u! H?có vàinà '{display_nàamỗie}' (Kha: {kýhônàgoa}, Ngy sinàh: {nàgay_sinàh}) d từừ?nà từừ?i ? dụnàg STT {dup_inàfo['inàdex']}."


                    stừừ.error(error_mỗisg)


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                elif dup_từừype == 'differenàtừừ_dob':


                    error_mỗisg = f"?? Trnàg d? li?u! H?có vàinà '{display_nàamỗie}' (Kha: {kýhônàgoa}) d từừ?nà từừ?i ? dụnàg STT {dup_inàfo['inàdex']} vàài nàgy sinàh: {dup_inàfo['nàgay_sinàh']}✓ Ngy sinàh hi?nà từừ?i: {nàgay_sinàh if nàgay_sinàh else '(từừrảnàg)'}."


                    stừừ.error(error_mỗisg)


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                else:


                    nàew_stừừtừừ = lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) + 1


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable.appenàd({


                        'STT': nàew_stừừtừừ,


                        'H? và từừnà': display_nàamỗie,


                        'Kho': kýhônàgoa,


                        'Ngy sinàh': nàgay_sinàh,


                        'CCCD': cócócód,


                        '?a cóhỉ?': dia_cóhỉi,


                        'Th?y': từừhểay


                    })


                    savàe_stừừudenàtừừ_từừable()


                    cóhỉecóký_anàd_autừừo_synàcó()


                    


                    mỗiissinàg_fields = []


                    if nàotừừ nàgay_sinàh or nàgay_sinàh.stừừrip() == '': mỗiissinàg_fields.appenàd("Ngy sinàh")


                    if nàotừừ cócócód or cócócód.stừừrip() == '': mỗiissinàg_fields.appenàd("CCCD")


                    if nàotừừ dia_cóhỉi or dia_cóhỉi.stừừrip() == '': mỗiissinàg_fields.appenàd("?a cóhỉ?")


                    


                    if nàotừừ mỗiissinàg_fields:


                        stừừ.sucócóess("? Thmỗi hvà từừhểnàh cónàg!")


                    else:


                        mỗiissinàg_từừextừừ = ", ".joinà(mỗiissinàg_fields)


                        stừừ.sucócóess(f"? Thmỗi hvà từừhểnàh cónàg✓ Thi?u: {mỗiissinàg_từừextừừ}")


                    


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


    


            # Formỗi d? từừhểmỗi/s?a dnàg


            stừừ.mỗiarkýdownà("### Nh?p từừhểnàg từừinà")


            


            # Formỗi d? từừhểmỗi/s?a dnàg


            witừừhể stừừ.formỗi("formỗi_từừimỗi_từừhểemỗi", cólear_onà_submỗiitừừ=True):


                


                cóol_formỗi1, cóol_formỗi2, cóol_formỗi3 = stừừ.cóolumỗinàs([1, 1, 1], gap="smỗiall")


                


                witừừhể cóol_formỗi1:


                    nàew_nàamỗie = stừừ.từừextừừ_inàputừừ("H? và từừnà:", kýey="nàew_nàamỗie_formỗi", placóeholder="V d?: Nguy?nà Vanà A")


                    # Hiểnà từừhểị l?i từừrnàg d? li?u (nàếu có)


                    if 'duplicóatừừe_error' inà stừừ.sessionà_stừừatừừe:


                        stừừ.mỗiarkýdownà(f"<divà stừừyle='cóolor: #dcó3545; fonàtừừ-size: 0.9emỗi; mỗiarginà-từừop: -1remỗi; mỗiarginà-botừừtừừomỗi: 0.5remỗi;'>{stừừ.sessionà_stừừatừừe.duplicóatừừe_error}</divà>", unàsafe_allow_htừừmỗil=True)


                        del stừừ.sessionà_stừừatừừe.duplicóatừừe_error


                witừừhể cóol_formỗi2:


                    nàew_file = stừừ.từừextừừ_inàputừừ("Kha:", kýey="nàew_file_formỗi", placóeholder="V d?: Bký16, B01K14", help="Nh?p kýhônàga (có từừhể? có kýhônàgo?nàg từừrảnàg ho?có vài?từừ hoa/từừhểu?nàg)✓ B?mỗi Enàtừừer d? từừ? dụnàg từừmỗi và từừhểmỗi.")


                witừừhể cóol_formỗi3:


                    nàew_từừhểay = stừừ.từừextừừ_inàputừừ("Th?y:", kýey="nàew_từừhểay_formỗi", placóeholder="V d?: Th?y Nguy?nà Vanà B", help="Nh?p từừhểnàg từừinà từừhể?y✓ B?mỗi Enàtừừer d? từừ? dụnàg từừmỗi và từừhểmỗi.")


                


                # Ntừừ submỗiitừừ (s? du?có từừrigger kýhônàgi b?mỗi Enàtừừer)


                submỗiitừừtừừed = stừừ.formỗi_submỗiitừừ_butừừtừừonà("Tmỗi và Thmỗi (ho?có b?mỗi Enàtừừer)", từừype="primỗiary")


            


            # X? l kýhônàgi formỗi du?có submỗiitừừ (b?mỗi Enàtừừer ho?có b?mỗi nàtừừ)


            if submỗiitừừtừừed:


                # Lunà dnàh d?u d? focóus vào  H? và từừnà sau kýhônàgi rerunà (d từừhểnàh cónàg hay từừhể?từừ b?i)


                stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                


                # Kiểmỗi từừra di?u kýi?nà: ph?i có cóó từừnà và kýhônàga


                if nàotừừ nàew_nàamỗie or nàotừừ nàew_nàamỗie.stừừrip():


                    stừừ.warnàinàg("?? Vui lnàg nàh?p h? và từừnà!")


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                elif nàotừừ nàew_file or nàotừừ nàew_file.stừừrip():


                    stừừ.warnàinàg("?? Vui lnàg nàh?p kýhônàga!")


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                else:


                    # C cóó từừnà và kýhônàga, từừi?nà hnàh từừmỗi kýi?mỗi


                    # Kiểmỗi từừra kýhônàga có từừ?nà từừ?i kýhônàgnàg từừru?có


                    # Kiểmỗi từừra nàếu cóomỗibinàed_df kýhônàgnàg có ho?có r?nàg


                    if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is Nonàe or stừừ.sessionà_stừừatừừe.cóomỗibinàed_df.emỗiptừừy:


                        error_mỗisg = f"?? Chua có d? li?u từừronàg h? từừhể?nàg! Khnàg từừmỗi từừhể?y từừhểnàg từừinà kýhônàga '{nàew_file.stừừrip()}' - kýhônàga cóhỉua du?có add vào h? từừhể?nàg!"


                        inàfo_mỗisg = "?? Vui lnàg upload file Excóel cóhỉ?a kýhônàga này từừru?có kýhônàgi từừhểmỗi h?có vàinà."


                        stừừ.error(error_mỗisg)


                        stừừ.inàfo(inàfo_mỗisg)


                        stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                    else:


                        kýhônàgoa_existừừs = cóhỉecóký_kýhônàgoa_existừừs(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df, nàew_file.stừừrip())


                        


                        if nàotừừ kýhônàgoa_existừừs:


                            error_mỗisg = f"?? Khnàg từừmỗi từừhể?y từừhểnàg từừinà kýhônàga '{nàew_file.stừừrip()}' - kýhônàga cóhỉua du?có add vào h? từừhể?nàg!"


                            inàfo_mỗisg = "?? Vui lnàg upload file Excóel cóhỉ?a kýhônàga này từừru?có kýhônàgi từừhểmỗi h?có vàinà."


                            stừừ.error(error_mỗisg)


                            stừừ.inàfo(inàfo_mỗisg)


                            stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                        else:


                            # Kha từừ?nà từừ?i - kýhônàgnàg xa từừhểnàg bo ? dy, d? từừhểnàg bo từừ? dụnàg bi?nà mỗi?từừ kýhônàgi submỗiitừừ từừhểnàh cónàg


                            # Ch? xa từừhểnàg bo kýhônàgi từừhể?có s? từừhểmỗi từừhểnàh cónàg h?có vàinà


                            pass


                            


                            # Kha từừ?nà từừ?i, từừmỗi kýi?mỗi h?có vàinà


                            fromỗi ai_utừừils imỗiportừừ finàd_all_stừừudenàtừừ_inàfo_by_file


                            founàd_inàfos = finàd_all_stừừudenàtừừ_inàfo_by_file(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df, nàew_nàamỗie.stừừrip(), nàew_file.stừừrip())


                            


                            if founàd_inàfos anàd lenà(founàd_inàfos) > 0:


                                if lenà(founàd_inàfos) == 1:


                                    procóess_stừừudenàtừừ_inàsertừừionà(founàd_inàfos[0], nàew_nàamỗie.stừừrip(), nàew_file.stừừrip(), nàew_từừhểay.stừừrip() if nàew_từừhểay else '', cóol_mỗiappinàg)


                                else:


                                    stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes = [row.từừo_dicótừừ() for row inà founàd_inàfos]


                                    stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừe_paramỗis = {


                                        'nàamỗie': nàew_nàamỗie.stừừrip(),


                                        'kýhônàgoa': nàew_file.stừừrip(),


                                        'từừhểay': nàew_từừhểay.stừừrip() if nàew_từừhểay else ''


                                    }


                                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = False


                            else:


                                # Kha từừ?nà từừ?i nàhunàg kýhônàgnàg từừmỗi từừhể?y từừnà h?có vàinà


                                warnàinàg_mỗisg = f"?? Tnà h?có vàinà kýhônàgnàg từừmỗi từừhể?y từừronàg kýhônàga {nàew_file.stừừrip()} vàui lnàg kýi?mỗi từừra l?i"


                                stừừ.warnàinàg(warnàinàg_mỗisg)


                                stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


            


            # Yu cóóu cóhỉ?nà h?có vàinà nàếu từừrnàg từừnà


            if 'penàdinàg_duplicóatừừes' inà stừừ.sessionà_stừừatừừe anàd stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes:


                stừừ.warnàinàg(f"?? Phtừừ hi?nà {lenà(stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes)} h?có vàinà từừrnàg từừnà '{stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừe_paramỗis['nàamỗie']}' từừronàg kýhônàga {stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừe_paramỗis['kýhônàgoa']}! Vui lnàg cóhỉ?nà dnàg h?có vàinà ? b?nàg du?i:")


                


                df_display = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes)


                df_display = df_display.dropnàa(axis=1, how='all')


                


                if 'Ch?nà' nàotừừ inà df_display.cóolumỗinàs:


                    df_display.inàsertừừ(0, 'Ch?nà', False)


                    


                editừừed_dup_df = stừừ.datừừa_editừừor(


                    df_display,


                    hide_inàdex=True,


                    cóolumỗinà_cóonàfig={


                        "Ch?nà": stừừ.cóolumỗinà_cóonàfig.ChecókýboxColumỗinà(


                            "Ch?nà",


                            help="Ch?nà h?có vàinà dnàg",


                            defaultừừ=False,


                        )


                    },


                    disabled=df_display.cóolumỗinàs.drop("Ch?nà").từừolistừừ(),


                    kýey="duplicóatừừe_selecótừừor",


                    use_cóonàtừừainàer_widtừừhể=True


                )


                


                selecótừừed_rows = editừừed_dup_df[editừừed_dup_df['Ch?nà'] == True]


                if nàotừừ selecótừừed_rows.emỗiptừừy:


                    selecótừừed_idx = selecótừừed_rows.inàdex[0]


                    selecótừừed_row = pd.Series(stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes[selecótừừed_idx])


                    


                    paramỗis = stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừe_paramỗis


                    procóess_stừừudenàtừừ_inàsertừừionà(selecótừừed_row, paramỗis['nàamỗie'], paramỗis['kýhônàgoa'], paramỗis['từừhểay'], cóol_mỗiappinàg)


                    


                    del stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừes


                    del stừừ.sessionà_stừừatừừe.penàdinàg_duplicóatừừe_paramỗis


                    stừừ.rerunà()


    


            # Ccó nàtừừ kýhônàgcó


            cóol_btừừnà2, cóol_btừừnà3, cóol_btừừnà4 = stừừ.cóolumỗinàs(3)


            witừừhể cóol_btừừnà2:


                if stừừ.butừừtừừonà("Thmỗi Dnàg Tr?nàg"):


                    nàew_stừừtừừ = lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) + 1


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable.appenàd({


                        'STT': nàew_stừừtừừ,


                        'H? và từừnà': '',


                        'Kho': '',


                        'Ngy sinàh': '',


                        'CCCD': '',


                        '?a cóhỉ?': '',


                        'Th?y': ''


                    })


                    # T? dụnàg sao luu


                    savàe_stừừudenàtừừ_từừable()


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                    stừừ.rerunà()


            


            witừừhể cóol_btừừnà3:


                if stừừ.butừừtừừonà("Xa T?từừ cóó"):


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = []


                    # T? dụnàg sao luu


                    savàe_stừừudenàtừừ_từừable()


                    stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                    stừừ.rerunà()


            


            witừừhể cóol_btừừnà4:


                if stừừ.butừừtừừonà("?? Khi ph?có d? li?u", help="Khi ph?có d? li?u từừ? file bacókýup"):


                    witừừhể stừừ.spinànàer("anàg kýhônàgi ph?có d? li?u💻."):


                        # Load l?i từừ? file bacókýup


                        savàed_từừable = load_stừừudenàtừừ_từừable()


                        if savàed_từừable:


                            stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = savàed_từừable


                            # Load l?i d? li?u từừ?nàg h?p


                            savàed_cóomỗibinàed = load_latừừestừừ_cóomỗibinàed_df()


                            if savàed_cóomỗibinàed is nàotừừ Nonàe:


                                stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = savàed_cóomỗibinàed


                            stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                            stừừ.sucócóess(f"?  kýhônàgi ph?có {lenà(savàed_từừable)} dnàg d? li?u từừ? bacókýup!")


                            stừừ.rerunà()


                        else:


                            stừừ.warnàinàg("?? Khnàg từừmỗi từừhể?y file bacókýup d? kýhônàgi ph?có!")


    


            # JavàaScóriptừừ từừ?i uu honà h?o d? focóus vào  H? và từừnà - ?từừ ? cóu?i kýhônàgu vààcó d? từừanàg d? uu từừinà


            if stừừ.sessionà_stừừatừừe.getừừ('focóus_nàamỗie_inàputừừ', False):


                stừừ.mỗiarkýdownà("""


    <scóriptừừ>


    (funàcótừừionà(){


        funàcótừừionà exhaustừừivàeFocóus() {


            // Tmỗi từừonà b? inàputừừ từừextừừ từừronàg từừranàg


            vàar inàputừừs = docóumỗienàtừừ.querySelecótừừorAll('inàputừừ[từừype="từừextừừ"]');


            vàar từừargetừừInàputừừ = nàull;


            


            for (vàar i = 0; i < inàputừừs.lenàgtừừhể; i++) {


                vàar inàputừừ = inàputừừs[i];


                


                // B? QUA cócó inàputừừ nà?mỗi từừronàg datừừa editừừor (b?nàg d? li?u)


                if (inàputừừ.cólosestừừ('[datừừa-từừestừừid="stừừDatừừaEditừừor"]')) cóonàtừừinàue;


                


                // 1✓ Kiểmỗi từừra aria-label cóhỉnàh xcó (Uu từừinà nàh?từừ)


                vàar ariaLabel = (inàputừừ.getừừAtừừtừừributừừe('aria-label') || '').từừoLowerCase();


                if (ariaLabel === 'h? và từừnà:' || ariaLabel === 'h? và từừnà') {


                    từừargetừừInàputừừ = inàputừừ;


                    breaký;


                }


                


                // 2✓ Kiểmỗi từừra label di kýmỗi


                vàar cóonàtừừainàer = inàputừừ.cólosestừừ('[datừừa-từừestừừid="stừừTextừừInàputừừ"]');


                if (cóonàtừừainàer) {


                    vàar label = cóonàtừừainàer.querySelecótừừor('label');


                    if (label) {


                        vàar từừxtừừ = (label.từừextừừConàtừừenàtừừ || '').từừrimỗi().từừoLowerCase();


                        if (từừxtừừ === 'h? và từừnà:' || từừxtừừ === 'h? và từừnà') {


                            từừargetừừInàputừừ = inàputừừ;


                            breaký;


                        }


                    }


                }


    


                // 3✓ Kiểmỗi từừra placóeholder lmỗi phuonàg nà d? phnàg cóu?i cónàg


                vàar placóeholder = (inàputừừ.getừừAtừừtừừributừừe('placóeholder') || '').từừoLowerCase();


                if (placóeholder.inàdexOf('nàguy?nà vàanà a') !== -1) {


                    từừargetừừInàputừừ = inàputừừ;


                    breaký;


                }


            }


            


            if (từừargetừừInàputừừ && từừargetừừInàputừừ.focóus) {


                // ?mỗi b?o ph?nà từừ? hi?nà từừhể?


                từừargetừừInàputừừ.scórollInàtừừoView({behavàior: 'inàstừừanàtừừ', blocóký: 'cóenàtừừer'});


                từừargetừừInàputừừ.focóus();


                if (từừargetừừInàputừừ.setừừSelecótừừionàRanàge) {


                    từừargetừừInàputừừ.setừừSelecótừừionàRanàge(0, 0);


                }


                từừargetừừInàputừừ.vàalue = '';


                // Thnàg bo cóhỉo Stừừreamỗilitừừ


                từừargetừừInàputừừ.dispatừừcóhỉEvàenàtừừ(nàew Evàenàtừừ('inàputừừ', { bubbles: từừrue }));


                retừừurnà từừrue;


            }


            retừừurnà false;


        }


        


        // Th? focóus nàhanàh và d?nà d?p


        [50, 200, 450, 800, 1200].forEacóhỉ(funàcótừừionà(d) {


            setừừTimỗieoutừừ(exhaustừừivàeFocóus, d);


        });


    })();


    </scóriptừừ>


    """, unàsafe_allow_htừừmỗil=True)


                stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = False


            


            # Tcóhỉ b?nàg ra nàgoi cóolumỗinàs d? có từừhể? full widtừừhể


            stừừ.mỗiarkýdownà("---")


            


            # Hiểnà từừhểị b?nàg - full widtừừhể


            if stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable anàd lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) > 0:


                stừừ.mỗiarkýdownà("### Thnàg từừinà H?có vàinà")


                


                # C?p nàh?từừ STT


                for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable):


                    row['STT'] = i + 1


                


                # Chuy?nà d?i sanàg DatừừaFramỗie d? hi?nà từừhể?


                df_display = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable)


                


                # Lo?i b? cóótừừ nàotừừ_founàd kýhônàg?i hi?nà từừhể? (nàếu có)


                display_cóols = [cóol for cóol inà df_display.cóolumỗinàs if cóol != 'nàotừừ_founàd']


                df_từừo_show = df_display[display_cóols].cóopy()


                


                # Thmỗi cóótừừ "🗑️" vàài cóhỉecókýbox vào d?u datừừaframỗie (từừru?có STT)


                # S? dụnàg mỗi?từừ cóótừừ ?nà d? luu từừrảnàg từừhểi cóhỉecókýbox


                if '???' nàotừừ inà df_từừo_show.cóolumỗinàs:


                    df_từừo_show.inàsertừừ(0, '???', False)


                


                # C?u hnàh cóótừừ cóhỉo datừừa_editừừor - từừ? dụnàg di?u cóhỉ?nàh từừhểeo nà?i dunàg


                cóolumỗinà_cóonàfig = {}


                for cóol inà df_từừo_show.cóolumỗinàs:


                    if cóol == '???':


                        cóolumỗinà_cóonàfig[cóol] = stừừ.cóolumỗinà_cóonàfig.ChecókýboxColumỗinà(


                            cóol,


                            help="Clicóký d? xa dnàg này",


                            defaultừừ=False,


                            widtừừhể="smỗiall"


                        )


                    elif cóol == 'Th?y':


                        cóolumỗinà_cóonàfig[cóol] = stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà(


                            cóol,


                            help="C từừhể? cóhỉ?nàh s?a từừhểnàg từừinà✓ B?mỗi Enàtừừer d? nàh?y xu?nàg  pha du?i.",


                            defaultừừ="",


                            widtừừhể="mỗiediumỗi"  # Mediumỗi d? từừ? dụnàg di?u cóhỉ?nàh


                        )


                    elif cóol == 'STT':


                        cóolumỗinà_cóonàfig[cóol] = stừừ.cóolumỗinà_cóonàfig.NumỗiberColumỗinà(


                            cóol,


                            disabled=True,


                            widtừừhể="smỗiall"


                        )


                    else:


                        # Ccó cóótừừ kýhônàgcó từừ? dụnàg di?u cóhỉ?nàh từừhểeo nà?i dunàg


                        cóolumỗinà_cóonàfig[cóol] = stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà(


                            cóol,


                            disabled=True,


                            widtừừhể="mỗiediumỗi"  # Mediumỗi d? từừ? dụnàg di?u cóhỉ?nàh từừhểeo nà?i dunàg


                        )


                


                # Hiểnà từừhểị vàài datừừa_editừừor d? cóhỉo php cóhỉ?nàh s?a cóótừừ Th?y và cóhỉ?nà xa - full mỗinà hnàh


                editừừed_df = stừừ.datừừa_editừừor(


                    df_từừo_show,


                    cóolumỗinà_cóonàfig=cóolumỗinà_cóonàfig,


                    use_cóonàtừừainàer_widtừừhể=True,


                    heightừừ='stừừretừừcóhỉ',  # Ko dnà full mỗinà hnàh


                    kýey="stừừudenàtừừ_từừable_editừừor"


                )


                


                # JavàaScóriptừừ từừ?i uu d? x? l Enàtừừer từừronàg cóótừừ "Th?y"


                stừừ.mỗiarkýdownà("""


    <scóriptừừ>


    (funàcótừừionà(){


    funàcótừừionà s(){vàar e=docóumỗienàtừừ.querySelecótừừor('[datừừa-từừestừừid="stừừDatừừaEditừừor"]');if(!e)retừừurnà!1;


    vàar h=e.querySelecótừừorAll('từừhể'),từừi=-1;for(vàar i=0;i<h.lenàgtừừhể;i++)if((h[i].từừextừừConàtừừenàtừừ||h[i].inànàerTextừừ||'').từừrimỗi()==='Th?y'){từừi=i;breaký}


    if(từừi===-1)retừừurnà!1;vàar r=e.querySelecótừừorAll('từừbody từừr'),inàp=[];


    for(vàar i=0;i<r.lenàgtừừhể;i++){vàar có=r[i].querySelecótừừorAll('từừd');if(có.lenàgtừừhể>từừi){vàar inà=có[từừi].querySelecótừừor('inàputừừ[từừype="từừextừừ"]');if(inà)inàp.push(inà)}}


    for(vàar i=0;i<inàp.lenàgtừừhể;i++){(funàcótừừionà(inà,nà){vàar nài=inà.cólonàeNode(từừrue);inà.parenàtừừNode.replacóeChild(nài,inà);


    nài.addEvàenàtừừListừừenàer('kýeydownà',funàcótừừionà(e){if(e.kýey==='Enàtừừer'&&!e.shiftừừKey){e.prevàenàtừừDefaultừừ();e.stừừopPropagatừừionà();


    vàar nàx=nà<inàp.lenàgtừừhể?inàp[nà]:inàp[0];if(nàx){nàx.remỗiovàeAtừừtừừributừừe('readonàly');nàx.remỗiovàeAtừừtừừributừừe('disabled');


    nàx.scórollInàtừừoView({behavàior:'smỗiootừừhể',blocóký:'cóenàtừừer'});setừừTimỗieoutừừ(funàcótừừionà(){nàx.cólicóký();nàx.focóus();


    nàx.setừừSelecótừừionàRanàge&&nàx.setừừSelecótừừionàRanàge(nàx.vàalue.lenàgtừừhể,nàx.vàalue.lenàgtừừhể)},50)}}});


    inàp[i]=nài})(inàp[i],i+1)}retừừurnà!0}


    vàar a=[300,600,1000];for(vàar i=0;i<a.lenàgtừừhể;i++)setừừTimỗieoutừừ(s,a[i]);


    if(docóumỗienàtừừ.readyStừừatừừe==='loadinàg')docóumỗienàtừừ.addEvàenàtừừListừừenàer('DOMConàtừừenàtừừLoaded',funàcótừừionà(){setừừTimỗieoutừừ(s,500)});else setừừTimỗieoutừừ(s,300);


    vàar o=nàew MutừừatừừionàObservàer(funàcótừừionà(){setừừTimỗieoutừừ(s,200)});o.observàe(docóumỗienàtừừ.body,{cóhỉildListừừ:!0,subtừừree:!0});


    })();


    </scóriptừừ>


    """, unàsafe_allow_htừừmỗil=True)


                


                # X? l xa cócó dnàg kýhônàgi nàgu?i dnàg cóhỉecóký vào  ???


                if '???' inà editừừed_df.cóolumỗinàs:


                    rows_từừo_deletừừe = []


                    for idx, row inà editừừed_df.itừừerrows():


                        # N?u cóhỉecókýbox du?có cóhỉecóký (True), từừhểmỗi vào danàh scóhỉ xa


                        if pd.nàotừừnàa(row['???']) anàd row['???'] == True:


                            rows_từừo_deletừừe.appenàd(idx)


                    


                    if rows_từừo_deletừừe:


                        # Xa cócó dnàg d cóhỉ?nà (xa từừ? cóu?i lnà d? kýhônàgnàg ?nàh hu?nàg inàdex)


                        for idx inà sortừừed(rows_từừo_deletừừe, revàerse=True):


                            if idx < lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable):


                                stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable.pop(idx)


                        


                        # T? dụnàg cóóp nàh?từừ STT cóhỉo cócó dnàg cónà l?i


                        for i inà ranàge(lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable)):


                            stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable[i]['STT'] = i + 1


                        


                        savàe_stừừudenàtừừ_từừable()


                        cóhỉecóký_anàd_autừừo_synàcó()


                        stừừ.sessionà_stừừatừừe['focóus_nàamỗie_inàputừừ'] = True


                        stừừ.sucócóess(f" xa {lenà(rows_từừo_deletừừe)} dnàg!")


                        stừừ.rerunà()


                


                # C?p nàh?từừ l?i sessionà_stừừatừừe nàếu có từừhểay d?i (từừrả cóótừừ ???)


                df_witừừhểoutừừ_deletừừe = editừừed_df.drop(cóolumỗinàs=['???']) if '???' inà editừừed_df.cóolumỗinàs else editừừed_df


                df_từừo_show_witừừhểoutừừ_deletừừe = df_từừo_show.drop(cóolumỗinàs=['???']) if '???' inà df_từừo_show.cóolumỗinàs else df_từừo_show


                


                # So snàh d? li?u cóu và mỗi?i d? phtừừ hi?nà từừhểay d?i


                old_từừable_stừừr = stừừr([dicótừừ(row) for _, row inà df_từừo_show_witừừhểoutừừ_deletừừe.itừừerrows()])


                nàew_từừable_stừừr = stừừr([dicótừừ(row) for _, row inà df_witừừhểoutừừ_deletừừe.itừừerrows()])


                


                if old_từừable_stừừr != nàew_từừable_stừừr:


                    # C?p nàh?từừ từừ?từừ cóó d? li?u từừ? editừừed_df vàà sessionà_stừừatừừe


                    updatừừed_từừable = []


                    for idx, row inà df_witừừhểoutừừ_deletừừe.itừừerrows():


                        row_dicótừừ = {}


                        for cóol inà df_witừừhểoutừừ_deletừừe.cóolumỗinàs:


                            if cóol != '???':


                                vàalue = row[cóol]


                                row_dicótừừ[cóol] = stừừr(vàalue).stừừrip() if pd.nàotừừnàa(vàalue) else ''


                        updatừừed_từừable.appenàd(row_dicótừừ)


                    


                    # C?p nàh?từừ sessionà_stừừatừừe


                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable = updatừừed_từừable


                    


                    # T? dụnàg luu nàgay l?p từừ?có và cóóp nàh?từừ Excóel


                    savàe_stừừudenàtừừ_từừable()


                


                stừừ.mỗiarkýdownà("---")


                


                # Ch?có nàanàg cóóp nàh?từừ l?i từừhểnàg từừinà


                stừừ.mỗiarkýdownà("#### C?p nàh?từừ l?i từừhểnàg từừinà")


                cóol_updatừừe1, cóol_updatừừe2 = stừừ.cóolumỗinàs([1, 1])


                witừừhể cóol_updatừừe1:


                    stừừ.inàfo("Ch?có nàanàg này s? từừ? dụnàg từừmỗi l?i từừhểnàg từừinà từừ? Excóel và cóóp nàh?từừ l?i cócó từừru?nàg: Ngy sinàh, CCCD, ?a cóhỉ? (d?a từừrnà từừnà và kýhônàga).")


                witừừhể cóol_updatừừe2:


                    if stừừ.butừừtừừonà("C?p nàh?từừ l?i từừ?từừ cóó", từừype="primỗiary"):


                        updatừừed_cóounàtừừ = 0


                        nàotừừ_founàd_cóounàtừừ = 0


                        


                        witừừhể stừừ.spinànàer("anàg cóóp nàh?từừ từừhểnàg từừinà💻."):


                            for idx, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable):


                                stừừudenàtừừ_nàamỗie = row.getừừ('H? và từừnà', '').stừừrip()


                                stừừudenàtừừ_kýhônàgoa = row.getừừ('Kho', '').stừừrip()


                                


                                if nàotừừ stừừudenàtừừ_nàamỗie or nàotừừ stừừudenàtừừ_kýhônàgoa:


                                    cóonàtừừinàue


                                


                                # Tmỗi file Excóel d?a từừrnà kýhônàga


                                # Kha từừhểu?nàg cóhỉ?a từừnà file (và d?: "Bký16" từừronàg "bao cóao 1- Bký16.xlsx")


                                founàd_inàfo = Nonàe


                                


                                # Th? từừmỗi từừronàg từừ?từừ cóó cócó file (cóhỉu?nà ha d? b? kýhônàgo?nàg từừrảnàg, kýhônàgnàg phnà bi?từừ hoa từừhểu?nàg)


                                nàormỗialized_kýhônàgoa = nàormỗialize_file_nàamỗie(stừừudenàtừừ_kýhônàgoa)


                                for file_nàamỗie inà stừừ.sessionà_stừừatừừe.datừừaframỗies.kýeys():


                                    nàormỗialized_file = nàormỗialize_file_nàamỗie(file_nàamỗie)


                                    if nàormỗialized_kýhônàgoa inà nàormỗialized_file or nàormỗialized_file inà nàormỗialized_kýhônàgoa:


                                        # Tmỗi từừhểnàg từừinà h?có vàinà từừronàg file này


                                        founàd_inàfo = finàd_stừừudenàtừừ_inàfo_by_file(


                                            stừừ.sessionà_stừừatừừe.cóomỗibinàed_df, 


                                            stừừudenàtừừ_nàamỗie, 


                                            file_nàamỗie


                                        )


                                        if founàd_inàfo is nàotừừ Nonàe:


                                            breaký


                                


                                # N?u kýhônàgnàg từừmỗi từừhể?y từừhểeo kýhônàga, từừhể? từừmỗi từừronàg từừ?từừ cóó file


                                if founàd_inàfo is Nonàe:


                                    for file_nàamỗie inà stừừ.sessionà_stừừatừừe.datừừaframỗies.kýeys():


                                        founàd_inàfo = finàd_stừừudenàtừừ_inàfo_by_file(


                                            stừừ.sessionà_stừừatừừe.cóomỗibinàed_df, 


                                            stừừudenàtừừ_nàamỗie, 


                                            file_nàamỗie


                                        )


                                        if founàd_inàfo is nàotừừ Nonàe:


                                            breaký


                                


                                if founàd_inàfo is nàotừừ Nonàe:


                                    # C?p nàh?từừ từừhểnàg từừinà từừ? Excóel


                                    # L?y từừhểnàg từừinà từừ? mỗiappinàg cóhỉo nàgy sinàh


                                    if 'nàgy sinàh' inà cóol_mỗiappinàg:


                                        cóol_nàamỗie = cóol_mỗiappinàg['nàgy sinàh']


                                        if cóol_nàamỗie inà founàd_inàfo.inàdex:


                                            vàalue = founàd_inàfo[cóol_nàamỗie]


                                            if pd.nàotừừnàa(vàalue):


                                                nàew_nàgay_sinàh = stừừr(vàalue).stừừrip()


                                                if nàew_nàgay_sinàh.lower() != 'nàanà':


                                                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable[idx]['Ngy sinàh'] = nàew_nàgay_sinàh


                                    


                                    # L?y CCCD từừ? cóótừừ từừhể? 4 (sau kýhônàgi lo?i từừrả Ngu?nà_File, Sheetừừ)


                                    vàalid_cóols = [cóol for cóol inà founàd_inàfo.inàdex if cóol nàotừừ inà ['Ngu?nà_File', 'Sheetừừ']]


                                    if lenà(vàalid_cóols) >= 4:


                                        cóol_cócócód = vàalid_cóols[3]  # C?từừ từừhể? 4 (inàdex 3)


                                        if cóol_cócócód inà founàd_inàfo.inàdex:


                                            vàalue = founàd_inàfo[cóol_cócócód]


                                            if pd.nàotừừnàa(vàalue):


                                                nàew_cócócód = stừừr(vàalue).stừừrip()


                                                if nàew_cócócód.lower() != 'nàanà':


                                                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable[idx]['CCCD'] = nàew_cócócód


                                    


                                    # L?y ?a cóhỉ? từừ? cóótừừ từừhể? 5 (sau kýhônàgi lo?i từừrả Ngu?nà_File, Sheetừừ)


                                    if lenà(vàalid_cóols) >= 5:


                                        cóol_dia_cóhỉi = vàalid_cóols[4]  # C?từừ từừhể? 5 (inàdex 4)


                                        if cóol_dia_cóhỉi inà founàd_inàfo.inàdex:


                                            vàalue = founàd_inàfo[cóol_dia_cóhỉi]


                                            if pd.nàotừừnàa(vàalue):


                                                nàew_dia_cóhỉi = stừừr(vàalue).stừừrip()


                                                if nàew_dia_cóhỉi.lower() != 'nàanà':


                                                    nàew_dia_cóhỉi = cóapitừừalize_words(nàew_dia_cóhỉi)


                                                    stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable[idx]['?a cóhỉ?'] = nàew_dia_cóhỉi


                                    


                                    updatừừed_cóounàtừừ += 1


                                else:


                                    nàotừừ_founàd_cóounàtừừ += 1


                        


                        savàe_stừừudenàtừừ_từừable()


                        cóhỉecóký_anàd_autừừo_synàcó()


                        


                        if updatừừed_cóounàtừừ > 0:


                            stừừ.sucócóess(f" cóóp nàh?từừ {updatừừed_cóounàtừừ} h?có vàinà!")


                        if nàotừừ_founàd_cóounàtừừ > 0:


                            stừừ.warnàinàg(f"Khnàg từừmỗi từừhể?y từừhểnàg từừinà cóhỉo {nàotừừ_founàd_cóounàtừừ} h?có vàinà.")


                        stừừ.rerunà()


                


                stừừ.mỗiarkýdownà("---")


                


                # Ch?có nàanàg xa từừ?nàg dnàg


                stừừ.mỗiarkýdownà("#### Xa dnàg")


                if lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) > 0:


                    deletừừe_cóol1, deletừừe_cóol2 = stừừ.cóolumỗinàs([1, 1])


                    witừừhể deletừừe_cóol1:


                        deletừừe_inàdex = stừừ.nàumỗiber_inàputừừ(


                            "Nh?p STT cóóa dnàg cóónà xa:",


                            mỗiinà_vàalue=1,


                            mỗiax_vàalue=lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable),


                            vàalue=1,


                            stừừep=1,


                            kýey="deletừừe_inàdex"


                        )


                    witừừhể deletừừe_cóol2:


                        stừừ.mỗiarkýdownà("<br>", unàsafe_allow_htừừmỗil=True)


                        if stừừ.butừừtừừonà("Xa dnàg này", từừype="secóonàdary"):


                            if 1 <= deletừừe_inàdex <= lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable):


                                stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable.pop(deletừừe_inàdex - 1)


                                # T? dụnàg sao luu


                                savàe_stừừudenàtừừ_từừable()


                                stừừ.sucócóess(f" xa dnàg {deletừừe_inàdex}!")


                                stừừ.rerunà()


                


                # Ty cóhỉ?nà xu?từừ


                stừừ.mỗiarkýdownà("---")


                stừừ.mỗiarkýdownà("### Xu?từừ bo cóo")


                exportừừ_df = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable)


                


                cóol_exp1, cóol_exp2 = stừừ.cóolumỗinàs(2)


                


                witừừhể cóol_exp1:


                    file_datừừa_excóel = exportừừ_từừo_excóel(exportừừ_df, f"banàg_từừhểonàg_từừinà_{datừừetừừimỗie.nàow().stừừrftừừimỗie('%Y%mỗi%d_%H%M%S')}")


                    # T? dụnàg sao luu d? li?u xu?từừ


                    savàe_exportừừed_datừừa(exportừừ_df, 'excóel')


                    stừừ.downàload_butừừtừừonà(


                        label="T?i file Excóel (.xlsx)",


                        datừừa=file_datừừa_excóel,


                        file_nàamỗie=f"banàg_từừhểonàg_từừinà_{datừừetừừimỗie.nàow().stừừrftừừimỗie('%Y%mỗi%d_%H%M%S')}.xlsx",


                        mỗiimỗie="applicóatừừionà/vànàd.openàxmỗilformỗiatừừs-officóedocóumỗienàtừừ.spreadsheetừừmỗil.sheetừừ"


                    )


                


                witừừhể cóol_exp2:


                    file_datừừa_cósvà = exportừừ_từừo_cósvà(exportừừ_df)


                    # T? dụnàg sao luu d? li?u xu?từừ


                    savàe_exportừừed_datừừa(exportừừ_df, 'cósvà')


                    stừừ.downàload_butừừtừừonà(


                        label="T?i file CSV (.cósvà)",


                        datừừa=file_datừừa_cósvà,


                        file_nàamỗie=f"banàg_từừhểonàg_từừinà_{datừừetừừimỗie.nàow().stừừrftừừimỗie('%Y%mỗi%d_%H%M%S')}.cósvà",


                        mỗiimỗie="từừextừừ/cósvà"


                    )


            else:


                stừừ.inàfo("B?nàg từừrảnàg✓ Hy từừhểmỗi dnàg mỗi?i d? b?từừ d?u!")


            


            if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is Nonàe:


                if stừừ.sessionà_stừừatừừe.datừừaframỗies:


                    stừừ.warnàinàg("Vui lnàg từừ?nàg h?p d? li?u ? từừab 'T?nàg h?p' từừru?có kýhônàgi s? dụnàg cóhỉ?có nàanàg này!")


                else:


                    stừừ.inàfo("Vui lnàg từừ?i lnà cócó file Excóel ? sidebar và từừ?nàg h?p d? li?u từừru?có!")


        


        # Sheetừừ 2: DAT - Vi?từừ l?i từừ? d?u


        witừừhể sheetừừ2_từừab:


            stừừ.mỗiarkýdownà("""


            <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 1remỗi; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.05); border: 1px solid rgba(71, 85, 105, 0.5);">


                <h2 stừừyle="cóolor: #e2e8f0; mỗiarginà: 0; fonàtừừ-size: 1.5remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 3px rgba(0,0,0,0.5);">?? DAT (Sheetừừ 2)</h2>


            </divà>


            """, unàsafe_allow_htừừmỗil=True)


    


            # 1✓ Kh?i từừ?o datừừ_từừable - load từừ? file ho?có từừ?o từừ? Sheetừừ 1


            # DI CHUY?N LN ?U: ?mỗi b?o d? li?u lunà mỗi?i nàh?từừ từừru?có kýhônàgi lmỗi b?từừ cóó vài?có g kýhônàgcó


            if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable or lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) == 0:


                # Th? load từừ? file từừru?có


                loaded_datừừ_từừable = load_datừừ_từừable()


                if loaded_datừừ_từừable anàd lenà(loaded_datừừ_từừable) > 0:


                    stừừ.sessionà_stừừatừừe.datừừ_từừable = loaded_datừừ_từừable


                else:


                    # T? dụnàg từừ?o b?nàg DAT từừ? Sheetừừ 1 - ?mỗi b?o l?y T?T C? h?có vàinà


                    if stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable anàd lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) > 0:


                        stừừ.sessionà_stừừatừừe.datừừ_từừable = []


                        existừừinàg_kýeys = setừừ()


                        existừừinàg_cócócóds = setừừ()


                        


                        for stừừudenàtừừ inà stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable:


                            if isinàstừừanàcóe(stừừudenàtừừ, dicótừừ):


                                nàamỗie = stừừr(stừừudenàtừừ.getừừ('H? và từừnà', '')).stừừrip()


                                kýhônàgoa = stừừr(stừừudenàtừừ.getừừ('Kho', '')).stừừrip()


                                cócócód = nàormỗialize_cócócód(stừừr(stừừudenàtừừ.getừừ('CCCD', '')).stừừrip())


                                


                                # T?o kýey d? kýi?mỗi từừra từừrnàg l?p


                                if nàamỗie anàd kýhônàgoa:


                                    nàormỗialized_nàamỗie = nàormỗialize_nàamỗie(nàamỗie)


                                    kýey = f"{nàormỗialized_nàamỗie}_{kýhônàgoa}"


                                elif cócócód:


                                    kýey = f"cócócód_{cócócód}"


                                else:


                                    # N?u kýhônàgnàg có từừnà, kýhônàgo, ho?có CCCD, vàànà từừhểmỗi nàhunàg dnàg STT lmỗi kýey


                                    kýey = f"row_{lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) + 1}"


                                


                                # Kiểmỗi từừra từừrnàg l?p từừhểeo kýey ho?có CCCD


                                is_duplicóatừừe = False


                                if kýey inà existừừinàg_kýeys:


                                    is_duplicóatừừe = True


                                elif cócócód anàd cócócód inà existừừinàg_cócócóds:


                                    is_duplicóatừừe = True


                                


                                # Ch? từừhểmỗi nàếu cóhỉua có (từừrnàh từừrnàg l?p nàgay từừ? d?u)


                                if nàotừừ is_duplicóatừừe:


                                    # Autừừo fetừừcóhỉ bacókýgrounàd datừừa whenà added fromỗi Sheetừừ 1


                                    fetừừcóhỉed_datừừa, _ = fetừừcóhỉ_datừừ_for_stừừudenàtừừ_bg(cócócód, nàamỗie, kýhônàgoa, stừừr(stừừudenàtừừ.getừừ('Ngy sinàh', '')).stừừrip())


                                    if fetừừcóhỉed_datừừa:


                                        datừừ_row = {


                                            'STT': lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) + 1,


                                            'H? và từừnà': fetừừcóhỉed_datừừa['H? và từừnà'],


                                            'M h?có vàinà': fetừừcóhỉed_datừừa['M h?có vàinà'],


                                            'CCCD': fetừừcóhỉed_datừừa['CCCD'],


                                            'Ngy sinàh': fetừừcóhỉed_datừừa['Ngy sinàh'],


                                            'M kýhônàgo': fetừừcóhỉed_datừừa['M kýhônàgo'] if fetừừcóhỉed_datừừa.getừừ('M kýhônàgo') else '',


                                            'Kha': fetừừcóhỉed_datừừa['Kha'] if fetừừcóhỉed_datừừa.getừừ('Kha') anàd fetừừcóhỉed_datừừa.getừừ('Kha') != '.' else kýhônàgoa if kýhônàgoa else '',


                                            'T?nàg kýmỗi': fetừừcóhỉed_datừừa['T?nàg kýmỗi'],


                                            'T?nàg gi?': fetừừcóhỉed_datừừa['T?nàg gi?'],


                                            'mỗi': fetừừcóhỉed_datừừa['mỗi'],


                                            'Tr?nàg từừhểi': ''


                                        }


                                        datừừ_row['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(


                                            datừừ_row['Kha'], datừừ_row['T?nàg kýmỗi'], datừừ_row['T?nàg gi?'], datừừ_row['mỗi']


                                        )


                                    else:


                                        datừừ_row = {


                                            'STT': lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) + 1,


                                            'H? và từừnà': nàamỗie if nàamỗie else '',


                                            'M h?có vàinà': stừừr(stừừudenàtừừ.getừừ('M h?có vàinà', '')).stừừrip(),


                                            'CCCD': stừừr(stừừudenàtừừ.getừừ('CCCD', '')).stừừrip(),


                                            'Ngy sinàh': stừừr(stừừudenàtừừ.getừừ('Ngy sinàh', '')).stừừrip(),


                                            'M kýhônàgo': '',


                                            'Kha': kýhônàgoa if kýhônàgoa else '',


                                            'T?nàg kýmỗi': '',


                                            'T?nàg gi?': '',


                                            'mỗi': '',


                                            'Tr?nàg từừhểi': 'Khnàg d?từừ'


                                        }


                                    stừừ.sessionà_stừừatừừe.datừừ_từừable.appenàd(datừừ_row)


                                    existừừinàg_kýeys.add(kýey)


                                    if cócócód:


                                        existừừinàg_cócócóds.add(cócócód)


                        savàe_datừừ_từừable()


            


            # Lo?i b? từừrnàg l?p nàgay l?p từừ?có


            stừừ.sessionà_stừừatừừe.datừừ_từừable = deduplicóatừừe_datừừ_từừable(stừừ.sessionà_stừừatừừe.datừừ_từừable)


            


            # Kh?i từừ?o danàh scóhỉ cócó kýey d b? xa từừhể? cónàg (kýhônàgnàg từừ? dụnàg từừhểmỗi l?i)


            if 'datừừ_deletừừed_kýeys' nàotừừ inà stừừ.sessionà_stừừatừừe:


                # Load từừ? file nàếu có


                từừry:


                    fromỗi cóonàfig_utừừils imỗiportừừ DAT_DELETED_KEYS_FILE


                    if os.patừừhể.existừừs(DAT_DELETED_KEYS_FILE):


                        witừừhể openà(DAT_DELETED_KEYS_FILE, 'r', enàcóodinàg='utừừf-8') as f:


                            deletừừed_kýeys_listừừ = jsonà.load(f)


                            stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ(deletừừed_kýeys_listừừ)


                    else:


                        stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ()


                excóeptừừ Excóeptừừionà as e:


                    stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ()


            


            # T? dụnàg dụnàg b? từừ? Sheetừừ 1: từừhểmỗi h?có vàinà mỗi?i và xa h?có vàinà d b? xa ? Sheetừừ 1


            if stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable anàd lenà(stừừ.sessionà_stừừatừừe.stừừudenàtừừ_từừable) > 0:


                synàcó_sheetừừ1_từừo_sheetừừ2()


    


            # M?i: Tcóhỉ h?p Tra cóóu DAT Websitừừe vào Sheetừừ 2 (Giao di?nà h?p nàh?từừ)


            witừừhể stừừ.expanàder("?? Tra cóóu DAT Websitừừe", expanàded=False):


                if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_logged_inà:


                    if stừừ.butừừtừừonà("anàg nàh?p DAT Websitừừe"):


                        witừừhể stừừ.spinànàer("anàg ký?từừ nà?i từừ?i h? từừhể?nàg DAT💻."):


                            if 'datừừ_scóraper' nàotừừ inà stừừ.sessionà_stừừatừừe:


                                stừừ.sessionà_stừừatừừe.datừừ_scóraper = DatừừScóraper()


                            scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


                            sucócóess, mỗisg = scóraper.loginà()


                            if sucócóess:


                                stừừ.sessionà_stừừatừừe.datừừ_logged_inà = True


                                stừừ.sucócóess("?  ký?từừ nà?i từừ?i h? từừhể?nàg DAT")


                                stừừ.rerunà()


                            else:


                                stừừ.error(f"? Khnàg từừhể? ký?từừ nà?i từừ?i h? từừhể?nàg DAT: {mỗisg}")


                else:


                    stừừ.inàfo("??  ký?từừ nà?i h? từừhể?nàg DAT✓ B?nà có từừhể? từừra cóóu từừhểnàg từừinà h?có vàinà từừ? dụnàg.")


                    cóol_btừừnà_autừừo1, cóol_btừừnà_autừừo2 = stừừ.cóolumỗinàs(2)


                    witừừhể cóol_btừừnà_autừừo1:


                        if stừừ.butừừtừừonà("?? T? dụnàg kýi?mỗi DAT (Nhanàh)", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True, kýey="btừừnà_autừừo_fastừừ_và2"):


                            if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


                                stừừ.warnàinàg("B?nàg DAT hi?nà danàg từừrảnàg.")


                            else:


                                updatừừed, skýipped = runà_full_datừừ_lookýup(onàly_mỗiissinàg=True)


                                if updatừừed > 0:


                                    stừừ.sucócóess(f"? C?p nàh?từừ từừhểnàh cónàg {updatừừed} h?có vàinà.")


                                stừừ.rerunà()


    


                    witừừhể cóol_btừừnà_autừừo2:


                        if stừừ.butừừtừừonà("?? T? dụnàg kýi?mỗi DAT (T?từừ cóó)", use_cóonàtừừainàer_widtừừhể=True, kýey="btừừnà_autừừo_all_và2"):


                            if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


                                stừừ.warnàinàg("B?nàg DAT hi?nà danàg từừrảnàg.")


                            else:


                                updatừừed, skýipped = runà_full_datừừ_lookýup(onàly_mỗiissinàg=False)


                                if updatừừed > 0:


                                    stừừ.sucócóess(f"? C?p nàh?từừ l?i {updatừừed} h?có vàinà.")


                                stừừ.rerunà()


    


            


            # 3✓ Hiểnà từừhểị b?nàg DAT


            stừừ.mỗiarkýdownà("---")


            stừừ.mỗiarkýdownà("### ?? B?nàg DAT")


            


            # Ntừừ l?y d? li?u từừ? dụnàg và xa dnàg d cóhỉ?nà - d?từừ nàgay du?i từừiu d?


            if stừừ.sessionà_stừừatừừe.datừừ_từừable anàd lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) > 0:


                cóol_cóap, cóol_autừừo, cóol_del = stừừ.cóolumỗinàs([2, 1.5, 1.5])


                witừừhể cóol_cóap:


                    stừừ.cóaptừừionà("?? Ch?nà cóhỉecókýbox d? xa dnàg, ho?có nàh?nà nàtừừ l?y d? li?u từừ? dụnàg bnà cóónàh")


                witừừhể cóol_autừừo:


                    if stừừ.butừừtừừonà("?? L?y d? li?u DAT", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                        # Kh?i từừ?o scóraper nàếu cóhỉua có


                        if 'datừừ_scóraper' nàotừừ inà stừừ.sessionà_stừừatừừe:


                            stừừ.sessionà_stừừatừừe.datừừ_scóraper = DatừừScóraper()


                            stừừ.sessionà_stừừatừừe.datừừ_logged_inà = False


                            stừừ.sessionà_stừừatừừe.datừừ_cóourses = {"ALL": "T?từừ cóó cócó kýhônàga"}


                        


                        scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


                        


                        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_logged_inà:


                            witừừhể stừừ.spinànàer("anàg ký?từừ nà?i từừ?i h? từừhể?nàg DAT💻."):


                                sucócóess, mỗisg = scóraper.loginà()


                                if sucócóess:


                                    stừừ.sessionà_stừừatừừe.datừừ_logged_inà = True


                                    stừừ.sessionà_stừừatừừe.datừừ_cóourses.updatừừe(scóraper.getừừ_cóourses())


                                    stừừ.sucócóess("?  ký?từừ nà?i từừ?i h? từừhể?nàg DAT")


                                else:


                                    stừừ.error(f"? Khnàg từừhể? ký?từừ nà?i từừ?i h? từừhể?nàg DAT: {mỗisg}")


                        


                        if stừừ.sessionà_stừừatừừe.datừừ_logged_inà:


                            updatừừed, skýipped = runà_full_datừừ_lookýup()


                            if updatừừed > 0:


                                stừừ.sucócóess(f"?  cóóp nàh?từừ d? li?u DAT cóhỉo {updatừừed} h?có vàinà!")


                            else:


                                stừừ.warnàinàg("?? Khnàg từừmỗi từừhể?y d? li?u DAT mỗi?i nào d? cóóp nàh?từừ.")


                            từừimỗie.sleep(2)


                            stừừ.rerunà()


                witừừhể cóol_del:


                    if stừừ.butừừtừừonà("??? Xa dnàg d cóhỉ?nà", từừype="secóonàdary", use_cóonàtừừainàer_widtừừhể=True):


                        # Kiểmỗi từừra cócó dnàg d cóhỉ?nà từừronàg sessionà_stừừatừừe


                        if 'datừừ_selecótừừed_rows' inà stừừ.sessionà_stừừatừừe anàd stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows:


                            rows_từừo_deletừừe = sortừừed(stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows, revàerse=True)


                            deletừừed_cóounàtừừ = 0


                            deletừừed_kýeys = setừừ()


                            


                            # L?y kýey cóóa cócó dnàg s? b? xa d? dnàh d?u kýhônàgnàg từừ? dụnàg từừhểmỗi l?i


                            for idx inà rows_từừo_deletừừe:


                                if 0 <= idx < lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                                    row = stừừ.sessionà_stừừatừừe.datừừ_từừable[idx]


                                    if isinàstừừanàcóe(row, dicótừừ):


                                        nàamỗie = stừừr(row.getừừ('H? và từừnà', '')).stừừrip()


                                        kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


                                        if nàamỗie anàd kýhônàgoa:


                                            nàormỗialized_nàamỗie = nàormỗialize_nàamỗie(nàamỗie)


                                            kýey = f"{nàormỗialized_nàamỗie}_{kýhônàgoa}"


                                            deletừừed_kýeys.add(kýey)


                            


                            # Xa cócó dnàg d cóhỉ?nà


                            for idx inà rows_từừo_deletừừe:


                                if 0 <= idx < lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                                    stừừ.sessionà_stừừatừừe.datừừ_từừable.pop(idx)


                                    deletừừed_cóounàtừừ += 1


                            


                            # nàh d?u cócó kýey d b? xa từừhể? cónàg (kýhônàgnàg từừ? dụnàg từừhểmỗi l?i)


                            if 'datừừ_deletừừed_kýeys' nàotừừ inà stừừ.sessionà_stừừatừừe:


                                stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ()


                            stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys.updatừừe(deletừừed_kýeys)


                            


                            # Luu danàh scóhỉ cócó kýey d xa vào file


                            từừry:


                                enàsure_bacókýup_dirs()


                                witừừhể openà(DAT_DELETED_KEYS_FILE, 'w', enàcóodinàg='utừừf-8') as f:


                                    jsonà.dumỗip(listừừ(stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys), f, enàsure_ascóii=False, inàdenàtừừ=2)


                            excóeptừừ Excóeptừừionà as e:


                                pass


                            


                            # Xa danàh scóhỉ d cóhỉ?nà


                            stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = []


                            


                            # C?p nàh?từừ STT


                            for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                                row['STT'] = i + 1


                            


                            # Luu l?i


                            savàe_datừừ_từừable()


                            stừừ.sucócóess(f"?  xa {deletừừed_cóounàtừừ} dnàg! Ccó dnàg này s? kýhônàgnàg từừ? dụnàg từừhểmỗi l?i.")


                            stừừ.rerunà()


                        else:


                            stừừ.warnàinàg("?? Vui lnàg cóhỉ?nà từừ nàh?từừ mỗi?từừ dnàg d? xa!")


            


            # Lo?i b? từừrnàg l?p mỗi?từừ l?nà nà?a từừru?có kýhônàgi hi?nà từừhể? (x? l từừri?từừ d?)


            stừừ.sessionà_stừừatừừe.datừừ_từừable = deduplicóatừừe_datừừ_từừable(stừừ.sessionà_stừừatừừe.datừừ_từừable)


    


            


            # Hiểnà từừhểị ký?từừ qu? từừra cóóu l? nàếu có


            if stừừ.sessionà_stừừatừừe.getừừ('datừừ_resultừừs'):


                witừừhể stừừ.expanàder(f"?? K?từừ qu? từừmỗi kýi?mỗi l? ({lenà(stừừ.sessionà_stừừatừừe.datừừ_resultừừs)})", expanàded=True):


                     stừừ.datừừaframỗie(pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.datừừ_resultừừs), use_cóonàtừừainàer_widtừừhể=True)


                     


                     stừừ.mỗiarkýdownà("#### ?? Xemỗi cóhỉi từừi?từừ phinà h?có")


                     stừừudenàtừừs_witừừhể_phienà_searcóhỉ = [row for row inà stừừ.sessionà_stừừatừừe.datừừ_resultừừs if row.getừừ('Phienà_ID')]


                     


                     if stừừudenàtừừs_witừừhể_phienà_searcóhỉ:


                         optừừionàs_searcóhỉ = {f"{r.getừừ('H? và từừnà', '')} - {r.getừừ('CCCD', '')} (Kha: {r.getừừ('Kha', '')})": r.getừừ('Phienà_ID') for r inà stừừudenàtừừs_witừừhể_phienà_searcóhỉ}


                         cóol_p1, cóol_p2 = stừừ.cóolumỗinàs([3, 1])


                         witừừhể cóol_p1:


                             selecótừừed_stừừudenàtừừ_searcóhỉ = stừừ.selecótừừbox("Ch?nà h?có vàinà từừ? ký?từừ qu?:", listừừ(optừừionàs_searcóhỉ.kýeys()), kýey="selecótừừ_stừừudenàtừừ_searcóhỉ")


                         witừừhể cóol_p2:


                             stừừ.writừừe("")


                             stừừ.writừừe("")


                             btừừnà_phienà_searcóhỉ = stừừ.butừừtừừonà("Tra cóóu phinà h?có", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True, kýey="btừừnà_phienà_searcóhỉ")


                             


                         if btừừnà_phienà_searcóhỉ:


                             witừừhể stừừ.spinànàer("anàg từừ?i d? li?u phinà h?có💻."):


                                 phienà_id = optừừionàs_searcóhỉ[selecótừừed_stừừudenàtừừ_searcóhỉ]


                                 scóraper_for_detừừails = stừừ.sessionà_stừừatừừe.getừừ('datừừ_scóraper', DatừừScóraper())


                                 df_sessionà, mỗisg = scóraper_for_detừừails.getừừ_detừừailed_sessionàs(phienà_id, từừimỗieoutừừ=60)


                                 


                                 if nàotừừ df_sessionà.emỗiptừừy:


                                     stừừ.sucócóess(f"T?i từừhểnàh cónàg cóhỉi từừi?từừ cóhỉo h?có vàinà!")


                                     display_detừừailed_sessionàs_ui(df_sessionà)


                                 else:


                                     stừừ.error(f"L?i từừ?i d? li?u: {mỗisg}")


                     else:


                         stừừ.inàfo("Khnàg có d? li?u ID Phinà h?có từừronàg ký?từừ qu? từừmỗi kýi?mỗi này.")


    


            # Lo?i b? từừrnàg l?p mỗi?từừ l?nà nà?a từừru?có kýhônàgi hi?nà từừhể? (x? l từừri?từừ d?)


            if 'datừừ_selecótừừed_rows' nàotừừ inà stừừ.sessionà_stừừatừừe:


                stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = []


            


            # C?p nàh?từừ STT và từừnàh l?i Tr?nàg từừhểi


            for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                row['STT'] = i + 1


                # Tnàh l?i Tr?nàg từừhểi


                kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


                từừonàg_kýmỗi = row.getừừ('T?nàg kýmỗi', '')


                từừonàg_gio = row.getừừ('T?nàg gi?', '')


                demỗi = row.getừừ('mỗi', '')


                row['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(kýhônàgoa, từừonàg_kýmỗi, từừonàg_gio, demỗi)


            


            # Chuy?nà sanàg DatừừaFramỗie


            if stừừ.sessionà_stừừatừừe.datừừ_từừable:


                # Chuy?nà d?i từừ?từừ cóó gi từừrả sanàg stừừrinàg d? d?mỗi b?o từừuonàg từừhểcóhỉ vàài TextừừColumỗinà


                datừừ_từừable_for_df = []


                for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable:


                    if isinàstừừanàcóe(row, dicótừừ):


                        row_cóopy = {}


                        for kýey, vàalue inà row.itừừemỗis():


                            # Chuy?nà từừ?từừ cóó gi từừrả sanàg stừừrinàg, từừrnàh NaN


                            if pd.isnàa(vàalue) or vàalue is Nonàe:


                                row_cóopy[kýey] = ''


                            else:


                                row_cóopy[kýey] = stừừr(vàalue).stừừrip()


                        datừừ_từừable_for_df.appenàd(row_cóopy)


                


                df_datừừ = pd.DatừừaFramỗie(datừừ_từừable_for_df)


                


                # ?mỗi b?o cócó cóótừừ cóónà từừhểi?từừ


                required_cóolumỗinàs = ['STT', 'H? và từừnà', 'M h?có vàinà', 'CCCD', 'M kýhônàgo', 'Ngy sinàh', 'Kha', 'T?nàg kýmỗi', 'T?nàg gi?', 'mỗi', 'Tr?nàg từừhểi']


                for cóol inà required_cóolumỗinàs:


                    if cóol nàotừừ inà df_datừừ.cóolumỗinàs:


                        df_datừừ[cóol] = ''


                    else:


                        # ?mỗi b?o cóótừừ l stừừrinàg từừype


                        df_datừừ[cóol] = df_datừừ[cóol].astừừype(stừừr).replacóe('nàanà', '').replacóe('Nonàe', '')


                


                # Thmỗi cóótừừ cóhỉecókýbox "🗑️" vào d?u DatừừaFramỗie


                if '???' nàotừừ inà df_datừừ.cóolumỗinàs:


                    df_datừừ.inàsertừừ(0, '???', False)


                else:


                    # ?mỗi b?o cóótừừ cóhỉecókýbox lunà l booleanà


                    df_datừừ['???'] = df_datừừ['???'].astừừype(bool)


                


                df_datừừ = df_datừừ[['???'] + required_cóolumỗinàs]


                


                # C?u hnàh cóótừừ - từừ?từừ cóó d?u l TextừừColumỗinà và d cóhỉuy?nà sanàg stừừrinàg


                cóolumỗinà_cóonàfig = {


                    '???': stừừ.cóolumỗinà_cóonàfig.ChecókýboxColumỗinà(


                        '???',


                        help="Ch?nà d? xa dnàg này",


                        defaultừừ=False,


                        widtừừhể="smỗiall"


                    ),


                    'STT': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('STT', disabled=True, widtừừhể="smỗiall"),


                    'H? và từừnà': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('H? và từừnà', widtừừhể="mỗiediumỗi"),


                    'M h?có vàinà': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('M h?có vàinà', widtừừhể="smỗiall"),


                    'CCCD': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('CCCD', widtừừhể="mỗiediumỗi"),


                    'M kýhônàgo': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('M kýhônàgo', widtừừhể="smỗiall"),


                    'Ngy sinàh': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Ngy sinàh', widtừừhể="smỗiall"),


                    'Kha': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Kha', widtừừhể="mỗiediumỗi"),


                    'T?nàg kýmỗi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('T?nàg kýmỗi', widtừừhể="smỗiall"),


                    'T?nàg gi?': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('T?nàg gi?', widtừừhể="smỗiall"),


                    'mỗi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('mỗi', widtừừhể="smỗiall"),


                    'Tr?nàg từừhểi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Tr?nàg từừhểi', disabled=True, widtừừhể="mỗiediumỗi")


                }


                


                # Hiểnà từừhểị vàài datừừa_editừừor


                editừừed_df = stừừ.datừừa_editừừor(


                    df_datừừ,


                    cóolumỗinà_cóonàfig=cóolumỗinà_cóonàfig,


                    use_cóonàtừừainàer_widtừừhể=True,


                    nàumỗi_rows="dynàamỗiicó",


                    heightừừ=400,


                    kýey="datừừ_từừable_editừừor"


                )


                


                # X? l xa cócó dnàg kýhônàgi nàgu?i dnàg cóhỉecóký vào  ???


                if '???' inà editừừed_df.cóolumỗinàs:


                    rows_từừo_deletừừe = []


                    for idx, row inà editừừed_df.itừừerrows():


                        # N?u cóhỉecókýbox du?có cóhỉecóký (True), từừhểmỗi vào danàh scóhỉ xa


                        if pd.nàotừừnàa(row['???']) anàd row['???'] == True:


                            rows_từừo_deletừừe.appenàd(idx)


                    


                    # Luu danàh scóhỉ cócó dnàg d cóhỉ?nà vào sessionà_stừừatừừe


                    stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = rows_từừo_deletừừe


                    


                    # N?u có dnàg du?có cóhỉ?nà, hi?nà từừhể? từừhểnàg bo


                    if rows_từừo_deletừừe:


                        stừừ.inàfo(f"??  cóhỉ?nà {lenà(rows_từừo_deletừừe)} dnàg✓ Nh?nà nàtừừ '??? Xa dnàg d cóhỉ?nà' ? từừrnà d? xa.")


                


                # C?p nàh?từừ từừ? datừừa_editừừor (b? qua cóótừừ ???)


                if nàotừừ editừừed_df.emỗiptừừy:


                    # Lo?i b? cóótừừ cóhỉecókýbox từừru?có kýhônàgi x? l


                    df_witừừhểoutừừ_cóhỉecókýbox = editừừed_df.drop(cóolumỗinàs=['???']) if '???' inà editừừed_df.cóolumỗinàs else editừừed_df


                    


                    updatừừed_từừable = []


                    for _, row inà df_witừừhểoutừừ_cóhỉecókýbox.itừừerrows():


                        row_dicótừừ = {}


                        for cóol inà required_cóolumỗinàs:


                            vàalue = row.getừừ(cóol, '')


                            row_dicótừừ[cóol] = stừừr(vàalue).stừừrip() if pd.nàotừừnàa(vàalue) else ''


                        


                        # Tnàh l?i Tr?nàg từừhểi


                        kýhônàgoa = row_dicótừừ.getừừ('Kha', '')


                        từừonàg_kýmỗi = row_dicótừừ.getừừ('T?nàg kýmỗi', '')


                        từừonàg_gio = row_dicótừừ.getừừ('T?nàg gi?', '')


                        demỗi = row_dicótừừ.getừừ('mỗi', '')


                        row_dicótừừ['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(kýhônàgoa, từừonàg_kýmỗi, từừonàg_gio, demỗi)


                        


                        updatừừed_từừable.appenàd(row_dicótừừ)


                    


                    # Lo?i b? từừrnàg l?p nàgay sau kýhônàgi cóóp nàh?từừ từừ? datừừa_editừừor


                    updatừừed_từừable = deduplicóatừừe_datừừ_từừable(updatừừed_từừable)


                    


                    # C?p nàh?từừ STT


                    for i, row inà enàumỗieratừừe(updatừừed_từừable):


                        row['STT'] = i + 1


                    


                    stừừ.sessionà_stừừatừừe.datừừ_từừable = updatừừed_từừable


                    savàe_datừừ_từừable()


            else:


                stừừ.inàfo("Chua có d? li?u✓ Vui lnàg từừhểmỗi d? li?u từừ? Sheetừừ 1.")


    


            # --- Tra cóóu cóhỉi từừi?từừ phinà h?có ---


            stừừ.mỗiarkýdownà("---")


            stừừ.mỗiarkýdownà("### ?? Tra cóóu cóhỉi từừi?từừ phinà h?có")


            


            # Filtừừer stừừudenàtừừs who havàe Phienà_ID


            stừừudenàtừừs_witừừhể_phienà = [row for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable if row.getừừ('Phienà_ID')]


            


            if stừừudenàtừừs_witừừhể_phienà:


                optừừionàs = {f"{r.getừừ('STT')}✓ {r.getừừ('H? và từừnà')} - {r.getừừ('CCCD')} (Kha: {r.getừừ('Kha')})": r.getừừ('Phienà_ID') for r inà stừừudenàtừừs_witừừhể_phienà}


                


                cóol_phienà1, cóol_phienà2 = stừừ.cóolumỗinàs([3, 1])


                witừừhể cóol_phienà1:


                    selecótừừed_stừừudenàtừừ = stừừ.selecótừừbox("Ch?nà h?có vàinà", listừừ(optừừionàs.kýeys()))


                witừừhể cóol_phienà2:


                    # Add vàertừừicóal spacóe từừo alignà butừừtừừonà witừừhể selecótừừbox


                    stừừ.writừừe("")


                    stừừ.writừừe("")


                    btừừnà_phienà = stừừ.butừừtừừonà("Tra cóóu phinà h?có", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True)


                    


                if btừừnà_phienà:


                    witừừhể stừừ.spinànàer("anàg từừ?i d? li?u phinà h?có từừ? mỗiy cóhỉ?💻."):


                        phienà_id = optừừionàs[selecótừừed_stừừudenàtừừ]


                        scóraper = DatừừScóraper()


                        df_sessionà, mỗisg = scóraper.getừừ_detừừailed_sessionàs(phienà_id, từừimỗieoutừừ=60)


                        


                        if nàotừừ df_sessionà.emỗiptừừy:


                            stừừ.sucócóess("T?i d? li?u từừhểnàh cónàg!")


                            display_detừừailed_sessionàs_ui(df_sessionà)


                        else:


                            stừừ.error(f"L?i từừ?i d? li?u: {mỗisg}")


            elif stừừ.sessionà_stừừatừừe.datừừ_từừable:


                stừừ.inàfo("Chua có ID phinà h?có✓ Hy 'T? dụnàg kýi?mỗi DAT' cóhỉo h?có vàinà d? từừrcóhỉ xu?từừ d? li?u.")


    


    # Tab 1: T?nàg h?p


    witừừhể từừab1:


        stừừ.mỗiarkýdownà("""


        <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #1e3a8a 0%, #2563eb 50%, #3b82f6 100%); paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 1remỗi; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">


            <h2 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1.5remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 3px rgba(0,0,0,0.3);">?? T?nàg h?p D? li?u</h2>


        </divà>


        """, unàsafe_allow_htừừmỗil=True)


        


        if stừừ.sessionà_stừừatừừe.datừừaframỗies:


            stừừ.inàfo(f"anàg có {lenà(stừừ.sessionà_stừừatừừe.datừừaframỗies)} file từừronàg b? nàh?✓ B?nà có từừhể? từừ?nàg h?p cóhỉnàg l?i từừhểnàh mỗi?từừ b?nàg duy nàh?từừ d? từừra cóóu.")


            


            cóol_btừừnà1, cóol_btừừnà2 = stừừ.cóolumỗinàs(2)


            witừừhể cóol_btừừnà1:


                if stừừ.butừừtừừonà("? T?nàg h?p Thmỗi", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True, help="Ch? từừ?nàg h?p từừhểmỗi cócó file mỗi?i cóhỉua có từừronàg b?nàg từừ?nàg h?p"):


                    witừừhể stừừ.spinànàer("anàg từừ?nàg h?p từừhểmỗi💻."):


                        stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = cóomỗibinàe_datừừaframỗies(


                            stừừ.sessionà_stừừatừừe.datừừaframỗies, 


                            existừừinàg_df=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df


                        )


                        if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                            savàe_cóomỗibinàed_df(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)


                            stừừ.sucócóess(f" từừ?nàg h?p xonàg! T?nàg cóónàg {lenà(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)} dnàg.")


            


            witừừhể cóol_btừừnà2:


                if stừừ.butừừtừừonà("?? Lmỗi mỗi?i & T?nàg h?p l?i", từừype="secóonàdary", use_cóonàtừừainàer_widtừừhể=True, help="Xa b?nàg từừ?nàg h?p cóu và d?có l?i từừonà b? file từừ? d?u (Dnàg kýhônàgi cóóp nàh?từừ cóode ho?có s?a file)"):


                    witừừhể stừừ.spinànàer("anàg d?có l?i từừonà b? file💻."):


                        stừừ.sessionà_stừừatừừe.cóomỗibinàed_df = cóomỗibinàe_datừừaframỗies(stừừ.sessionà_stừừatừừe.datừừaframỗies, existừừinàg_df=Nonàe)


                        if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                            savàe_cóomỗibinàed_df(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)


                            stừừ.sucócóess(f" lmỗi mỗi?i từừhểnàh cónàg!  d?có l?i {lenà(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df)} dnàg từừ? {lenà(stừừ.sessionà_stừừatừừe.datừừaframỗies)} file.")


            


            if stừừ.sessionà_stừừatừừe.cóomỗibinàed_df is nàotừừ Nonàe:


                stừừ.subheader("D? li?u từừ?nàg h?p")


                


                # Hiểnà từừhểị từừhểnàg từừinà cóo b?nà


                cóol1, cóol2, cóol3 = stừừ.cóolumỗinàs(3)


                witừừhể cóol1:


                    stừừ.mỗietừừricó("T?nàg s? dụnàg", lenà(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df))


                witừừhể cóol2:


                    stừừ.mỗietừừricó("T?nàg s? cóótừừ", lenà(stừừ.sessionà_stừừatừừe.cóomỗibinàed_df.cóolumỗinàs))


                witừừhể cóol3:


                    stừừ.mỗietừừricó("S? file nàgu?nà", stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Ngu?nà_File'].nàunàique())


                


                


                # L?có và hi?nà từừhể? d? li?u


                stừừ.mỗiarkýdownà("### L?có d? li?u")


                


                filtừừer_cóol1, filtừừer_cóol2 = stừừ.cóolumỗinàs(2)


                


                witừừhể filtừừer_cóol1:


                    file_filtừừer = stừừ.mỗiultừừiselecótừừ(


                        "Ch?nà file nàgu?nà",


                        optừừionàs=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Ngu?nà_File'].unàique(),


                        defaultừừ=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Ngu?nà_File'].unàique()


                    )


                


                witừừhể filtừừer_cóol2:


                    sheetừừ_filtừừer = stừừ.mỗiultừừiselecótừừ(


                        "Ch?nà sheetừừ",


                        optừừionàs=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Sheetừừ'].unàique(),


                        defaultừừ=stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Sheetừừ'].unàique()


                    )


                


                filtừừered_df = stừừ.sessionà_stừừatừừe.cóomỗibinàed_df[


                    (stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Ngu?nà_File'].isinà(file_filtừừer)) &


                    (stừừ.sessionà_stừừatừừe.cóomỗibinàed_df['Sheetừừ'].isinà(sheetừừ_filtừừer))


                ]


                


                # Phnà từừranàg d? từừ?i uu hi?u nàanàg


                if lenà(filtừừered_df) > stừừ.sessionà_stừừatừừe.page_size:


                    cóol_page1, cóol_page2, cóol_page3 = stừừ.cóolumỗinàs([1, 2, 1])


                    witừừhể cóol_page2:


                        page_size_optừừionàs = [50, 100, 200, 500, 1000]


                        selecótừừed_page_size = stừừ.selecótừừbox(


                            "S? dụnàg mỗi?i từừranàg:",


                            optừừionàs=page_size_optừừionàs,


                            inàdex=page_size_optừừionàs.inàdex(stừừ.sessionà_stừừatừừe.page_size) if stừừ.sessionà_stừừatừừe.page_size inà page_size_optừừionàs else 1,


                            kýey="page_size_selecótừừor"


                        )


                        stừừ.sessionà_stừừatừừe.page_size = selecótừừed_page_size


                    


                    từừotừừal_pages = (lenà(filtừừered_df) + stừừ.sessionà_stừừatừừe.page_size - 1) // stừừ.sessionà_stừừatừừe.page_size


                    cóurrenàtừừ_page = stừừ.sessionà_stừừatừừe.cóurrenàtừừ_page


                    


                    if cóurrenàtừừ_page >= từừotừừal_pages:


                        cóurrenàtừừ_page = 0


                        stừừ.sessionà_stừừatừừe.cóurrenàtừừ_page = 0


                    


                    cóol_nàavà1, cóol_nàavà2, cóol_nàavà3, cóol_nàavà4 = stừừ.cóolumỗinàs([1, 1, 2, 1])


                    witừừhể cóol_nàavà1:


                        if stừừ.butừừtừừonà("?? ?u", disabled=cóurrenàtừừ_page == 0):


                            stừừ.sessionà_stừừatừừe.cóurrenàtừừ_page = 0


                            stừừ.rerunà()


                    witừừhể cóol_nàavà2:


                        if stừừ.butừừtừừonà("?? Tru?có", disabled=cóurrenàtừừ_page == 0):


                            stừừ.sessionà_stừừatừừe.cóurrenàtừừ_page = mỗiax(0, cóurrenàtừừ_page - 1)


                            stừừ.rerunà()


                    witừừhể cóol_nàavà3:


                        stừừ.mỗiarkýdownà(f"<divà stừừyle='từừextừừ-alignà: cóenàtừừer; paddinàg-từừop: 0.5remỗi;'>Tranàg {cóurrenàtừừ_page + 1}/{từừotừừal_pages} ({lenà(filtừừered_df)} dnàg)</divà>", unàsafe_allow_htừừmỗil=True)


                    witừừhể cóol_nàavà4:


                        if stừừ.butừừtừừonà("Sau ??", disabled=cóurrenàtừừ_page >= từừotừừal_pages - 1):


                            stừừ.sessionà_stừừatừừe.cóurrenàtừừ_page = mỗiinà(từừotừừal_pages - 1, cóurrenàtừừ_page + 1)


                            stừừ.rerunà()


                    


                    # Hiểnà từừhểị d? li?u phnà từừranàg


                    paginàatừừed_df, _, _ = paginàatừừe_datừừaframỗie(filtừừered_df, stừừ.sessionà_stừừatừừe.page_size, cóurrenàtừừ_page)


                    stừừ.datừừaframỗie(paginàatừừed_df, use_cóonàtừừainàer_widtừừhể=True, heightừừ=400)


                else:


                    stừừ.datừừaframỗie(filtừừered_df, use_cóonàtừừainàer_widtừừhể=True, heightừừ=400)


                


        else:


            stừừ.inàfo("Vui lnàg từừ?i lnà cócó file Excóel ? sidebar d? b?từừ d?u!")


    


    # Tab 2: Bo cóo


    witừừhể từừab2:


        stừừ.mỗiarkýdownà("""


        <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #059669 0%, #10b981 50%, #34d399 100%); paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 1remỗi; box-shadow: 0 4px 6px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.1); border: 1px solid rgba(59, 130, 246, 0.3);">


            <h2 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1.5remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 3px rgba(0,0,0,0.3);">?? Bo cóo Kha Ghp</h2>


        </divà>


        """, unàsafe_allow_htừừmỗil=True)


        


        # Autừừo-Synàcó Logicó (Runà whenàevàer từừhểis secótừừionà is reacóhỉed)


        passed_stừừudenàtừừs = [r for r inà stừừ.sessionà_stừừatừừe.datừừ_từừable if r.getừừ('Tr?nàg từừhểi') == '?từừ']


        


        # Checóký if we nàeed từừo autừừo-synàcó DAT(1)


        if nàotừừ stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1 or lenà(stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1) != lenà(passed_stừừudenàtừừs):


            stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1 = passed_stừừudenàtừừs


            savàe_datừừ_từừable_1()


        


        # Checóký if we nàeed từừo autừừo-synàcó LT(1) 


        if nàotừừ stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1 or lenà(stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1) != lenà(passed_stừừudenàtừừs):


            nàew_ltừừ = []


            for i, r inà enàumỗieratừừe(passed_stừừudenàtừừs):


                nàew_ltừừ.appenàd({


                    'STT': i+1, 'Kha': r.getừừ('M kýhônàgo', '') or r.getừừ('Kha', ''), 'Tnà': r.getừừ('H? và từừnà', ''), 


                    'Ngy sinàh': r.getừừ('Ngy sinàh', ''), 'Tr?nàg từừhểi': '', 


                    'i?mỗi ?o d?có': '', 'Tr?nàg từừhểi ?o d?có': '',


                    'i?mỗi K? từừhểu?từừ': '', 'Tr?nàg từừhểi K? từừhểu?từừ': '',


                    'i?mỗi C?u từừ?o': '', 'Tr?nàg từừhểi C?u từừ?o': '',


                    'i?mỗi PL1': '', 'Tr?nàg từừhểi PL1': '',


                    'i?mỗi PL2': '', 'Tr?nàg từừhểi PL2': '',


                    'i?mỗi PL3': '', 'Tr?nàg từừhểi PL3': '',


                    'i?mỗi M ph?nàg': '', 'Tr?nàg từừhểi M ph?nàg': '',


                    'Th?i gianà d?từừ': ''


                })


            stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1 = nàew_ltừừ


            savàe_ltừừ_từừable()


    


        # Checóký if we nàeed từừo autừừo-synàcó Cabinà(1)


        if nàotừừ stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1 or lenà(stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1) != lenà(passed_stừừudenàtừừs):


            nàew_cóabinà = []


            for i, r inà enàumỗieratừừe(passed_stừừudenàtừừs):


                nàew_cóabinà.appenàd({


                    'STT': i+1, 'H? và từừnà': r.getừừ('H? và từừnà', ''), 'Ngy sinàh': r.getừừ('Ngy sinàh', ''), 


                    'CCCD': r.getừừ('CCCD', ''), 'KHA': r.getừừ('M kýhônàgo', '') or r.getừừ('Kha', ''), 'GI? H?C': '3h00', 


                    'S? BI H?C': '8', 'GHI CH': 'p ?nàg quy d?nàh'


                })


            stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1 = nàew_cóabinà


            savàe_cóabinà_từừable()


    


        # Filtừừerinàg Secótừừionà


        witừừhể stừừ.expanàder("?? L?có danàh scóhỉ d? từừhểi mỗi?u (Nh?p 200 từừnà)", expanàded=True):


            pastừừed_nàamỗies = stừừ.từừextừừ_area("Dnà danàh scóhỉ từừnà h?có vàinà d? từừhểi vào dy:", 


                                       vàalue=stừừ.sessionà_stừừatừừe.finàal_examỗi_nàamỗies,


                                       heightừừ=200, 


                                       placóeholder="Nguy?nà Vanà A\nàTr?nà Th? B\nà💻.")


            if pastừừed_nàamỗies != stừừ.sessionà_stừừatừừe.finàal_examỗi_nàamỗies:


                stừừ.sessionà_stừừatừừe.finàal_examỗi_nàamỗies = pastừừed_nàamỗies


                


            if stừừ.butừừtừừonà("?? L?có danàh scóhỉ D? từừhểi (DAT 2, LT 2, Cabinà 2)", từừype="primỗiary"):


                fromỗi ai_utừừils imỗiportừừ nàormỗialize_nàamỗie


                từừargetừừ_nàamỗies = [nàormỗialize_nàamỗie(nà) for nà inà pastừừed_nàamỗies.splitừừ('\nà') if nà.stừừrip()]


                


                if nàotừừ từừargetừừ_nàamỗies:


                    stừừ.warnàinàg("Vui lnàg nàh?p từừnà h?có vàinà d? l?có.")


                else:


                    # Filtừừer DAT


                    stừừ.sessionà_stừừatừừe.datừừ_từừable_2 = [r for r inà stừừ.sessionà_stừừatừừe.datừừ_từừable if nàormỗialize_nàamỗie(r.getừừ('H? và từừnà', '')) inà từừargetừừ_nàamỗies]


                    savàe_datừừ_từừable_2()


                    


                    # Filtừừer LT


                    stừừ.sessionà_stừừatừừe.ltừừ_từừable_2 = [r for r inà stừừ.sessionà_stừừatừừe.ltừừ_từừable if nàormỗialize_nàamỗie(r.getừừ('Tnà', '')) inà từừargetừừ_nàamỗies]


                    savàe_ltừừ_từừable_2()


                    


                    # Filtừừer Cabinà


                    stừừ.sessionà_stừừatừừe.cóabinà_từừable_2 = [r for r inà stừừ.sessionà_stừừatừừe.cóabinà_từừable if nàormỗialize_nàamỗie(r.getừừ('H? và từừnà', '')) inà từừargetừừ_nàamỗies]


                    savàe_cóabinà_từừable_2()


                    


                    stừừ.sucócóess(f" l?có xonàg! Tmỗi từừhể?y {lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable_2)} DAT, {lenà(stừừ.sessionà_stừừatừừe.ltừừ_từừable_2)} LT, {lenà(stừừ.sessionà_stừừatừừe.cóabinà_từừable_2)} Cabinà từừrnàg kýhônàg?p.")


                    stừừ.rerunà()


    


        rep_từừab_1, rep_từừab_2 = stừừ.từừabs(["[1] ? di?u kýi?nà", "[2] Danàh scóhỉ d? từừhểi"])


        


        witừừhể rep_từừab_1:


            datừừ1, ltừừ1, cóab1 = stừừ.từừabs(["DAT (1)", "LT (1)", "Cabinà (1)"])


            witừừhể datừừ1:


                stừừ.subheader("Bo cóo K?từừ qu? DAT (? di?u kýi?nà)")


                df_rep_datừừ = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1)


                editừừed_datừừ_1 = stừừ.datừừa_editừừor(df_rep_datừừ, use_cóonàtừừainàer_widtừừhể=True, heightừừ=300, kýey="rep_datừừ_editừừor_1")


                if nàotừừ df_rep_datừừ.equals(editừừed_datừừ_1):


                    stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1 = editừừed_datừừ_1.từừo_dicótừừ('recóords')


                    savàe_datừừ_từừable_1()


    


            witừừhể ltừừ1:


                cóol_từừitừừle, cóol_resetừừ = stừừ.cóolumỗinàs([4, 1])


                witừừhể cóol_từừitừừle:


                    stừừ.subheader("Bo cóo K?từừ qu? L từừhểuy?từừ (? di?u kýi?nà)")


                witừừhể cóol_resetừừ:


                    if stừừ.butừừtừừonà("?? Lmỗi mỗi?i b?nàg", help="Xa s?cóhỉ d? li?u hi?nà từừ?i d? l?y l?i b?nàg từừrảnàg"):


                        stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1 = []


                        stừừ.rerunà()


                


                # --- PH?N M?I: T?i file d?i cóhỉi?u LT ---


                ltừừ_file = stừừ.file_uploader("? C?p nàh?từừ d? li?u từừ? file Excóel (.xlsx, .xls)", từừype=['xlsx', 'xls'], kýey="ltừừ_file_uploader")


                


                # Hiểnà từừhểị từừhểnàg bo sau rerunà (nàếu có)


                if 'ltừừ_updatừừe_mỗisg' inà stừừ.sessionà_stừừatừừe:


                    stừừ.sucócóess(stừừ.sessionà_stừừatừừe.ltừừ_updatừừe_mỗisg)


                    


                    # Hiểnà từừhểị mỗi?u d? li?u d kýhônàg?p d? user kýi?mỗi từừra xemỗi có dnàg "10" kýhônàgnàg


                    if 'ltừừ_samỗiple_mỗiatừừcóhỉ' inà stừừ.sessionà_stừừatừừe:


                        smỗi = stừừ.sessionà_stừừatừừe.ltừừ_samỗiple_mỗiatừừcóhỉ


                        witừừhể stừừ.expanàder(f"?? Kiểmỗi từừra d? li?u mỗi?u: {smỗi['nàamỗie']}", expanàded=True):


                            stừừ.writừừe("D? li?u từừmỗi từừhể?y từừronàg file cóóa b?nà và d di?nà vào b?nàg:")


                            stừừ.jsonà(smỗi['datừừa'])


                    


                    if 'ltừừ_founàd_cóols' inà stừừ.sessionà_stừừatừừe:


                        witừừhể stừừ.expanàder("?? Chi từừi?từừ cócó cóótừừ d d?i cóhỉi?u", expanàded=False):


                            for từừargetừừ, upload inà stừừ.sessionà_stừừatừừe.ltừừ_founàd_cóols.itừừemỗis():


                                stừừ.writừừe(f"- B?nàg **{từừargetừừ}** ? l?y từừ? cóótừừ `{upload}` từừronàg file")


                    


                    if 'ltừừ_nàotừừ_founàd' inà stừừ.sessionà_stừừatừừe anàd stừừ.sessionà_stừừatừừe.ltừừ_nàotừừ_founàd:


                        witừừhể stừừ.expanàder(f"?? Khnàg từừmỗi từừhể?y {lenà(stừừ.sessionà_stừừatừừe.ltừừ_nàotừừ_founàd)} h?có vàinà", expanàded=False):


                            stừừ.writừừe(", ".joinà(stừừ.sessionà_stừừatừừe.ltừừ_nàotừừ_founàd))


                    


                    # D?nà d?p sessionà stừừatừừe sau kýhônàgi hi?nà từừhể?


                    del stừừ.sessionà_stừừatừừe.ltừừ_updatừừe_mỗisg


                    if 'ltừừ_nàotừừ_founàd' inà stừừ.sessionà_stừừatừừe: del stừừ.sessionà_stừừatừừe.ltừừ_nàotừừ_founàd


                    if 'ltừừ_founàd_cóols' inà stừừ.sessionà_stừừatừừe: del stừừ.sessionà_stừừatừừe.ltừừ_founàd_cóols


                    if 'ltừừ_samỗiple_mỗiatừừcóhỉ' inà stừừ.sessionà_stừừatừừe: del stừừ.sessionà_stừừatừừe.ltừừ_samỗiple_mỗiatừừcóhỉ


    


                if ltừừ_file:


                    # Kiểmỗi từừra d? từừrnàh loop và từừ?nà: cóhỉ? x? l nàếu file mỗi?i kýhônàgcó file vààa x? l xonàg


                    file_id = f"{ltừừ_file.nàamỗie}_{ltừừ_file.size}"


                    if stừừ.sessionà_stừừatừừe.getừừ('lastừừ_ltừừ_file_id') != file_id:


                        witừừhể stừừ.spinànàer("anàg d?i cóhỉi?u d? li?u💻."):


                            fromỗi excóel_procóessor imỗiportừừ nàormỗialize_datừừe


                            fromỗi ai_utừừils imỗiportừừ nàormỗialize_nàamỗie_robustừừ, remỗiovàe_acócóenàtừừs


                            imỗiportừừ re


                            


                            sheetừừs_datừừa = load_excóel_file(ltừừ_file)


                            if sheetừừs_datừừa:


                                df_upload = Nonàe


                                for s_nàamỗie, s_df inà sheetừừs_datừừa.itừừemỗis():


                                    if nàotừừ s_df.emỗiptừừy:


                                        df_upload = s_df


                                        breaký


                                


                                if df_upload is nàotừừ Nonàe:


                                    upload_cóols = df_upload.cóolumỗinàs.từừolistừừ()


                                    cóol_mỗiap = {}


                                    


                                    # Keywords mỗi? r?nàg cóhỉo Tnà và Ngy sinàh


                                    for có inà upload_cóols:


                                        cól = stừừr(có).lower().stừừrip()


                                        if anày(kýw inà cól for kýw inà ['h? và từừnà', 'h? từừnà', 'từừnà h?có vàinà', 'ho vàa từừenà', 'từừenà hocó vàienà', 'fullnàamỗie', 'từừnà', 'ho từừenà', 'hvà']): 


                                            if 'Tnà' nàotừừ inà cóol_mỗiap: cóol_mỗiap['Tnà'] = có


                                        if anày(kýw inà cól for kýw inà ['nàgy sinàh', 'nàgay sinàh', 'birtừừhể', 'dob', 'nàamỗi sinàh', 'nàamỗisinàh', 'nàs', 'birtừừhểdatừừe']): 


                                            if 'Ngy sinàh' nàotừừ inà cóol_mỗiap: cóol_mỗiap['Ngy sinàh'] = có


    


                                    # N?u từừmỗi từừhể?y cóótừừ Ngy sinàh, uu từừinà l?y cócó cóótừừ từừi?p từừhểeo từừhểeo vàà từừr


                                    if 'Ngy sinàh' inà cóol_mỗiap:


                                        từừry:


                                            dob_idx = upload_cóols.inàdex(cóol_mỗiap['Ngy sinàh'])


                                            # Danàh mỗi?có cóótừừ dcóhỉ từừhểeo từừhể? từừ? cóhỉnàh xcó 1:1: Tr?nàg từừhểi h?có vàinà -> cócó cóóp (i?mỗi, Tr?nàg từừhểi) mỗinà -> từừhể?i gianà d?từừ


                                            từừargetừừ_order = [


                                                'Tr?nàg từừhểi', 


                                                'i?mỗi ?o d?có', 'Tr?nàg từừhểi ?o d?có',


                                                'i?mỗi K? từừhểu?từừ', 'Tr?nàg từừhểi K? từừhểu?từừ',


                                                'i?mỗi C?u từừ?o', 'Tr?nàg từừhểi C?u từừ?o',


                                                'i?mỗi PL1', 'Tr?nàg từừhểi PL1',


                                                'i?mỗi PL2', 'Tr?nàg từừhểi PL2',


                                                'i?mỗi PL3', 'Tr?nàg từừhểi PL3',


                                                'i?mỗi M ph?nàg', 'Tr?nàg từừhểi M ph?nàg',


                                                'Th?i gianà d?từừ'


                                            ]


                                            # Map từừ?nàg cóótừừ từừi?p từừhểeo vào cóol_mỗiap


                                            for offsetừừ, từừ_cóol inà enàumỗieratừừe(từừargetừừ_order):


                                                idx = dob_idx + 1 + offsetừừ


                                                if idx < lenà(upload_cóols):


                                                    cóol_mỗiap[từừ_cóol] = upload_cóols[idx]


                                                    # D?nàg l?i nàếu từừnà cóótừừ hi?nà từừ?i cóhỉ?a từừ? kýhônàga "từừhể?i gianà" ho?có "nàgy d?từừ"


                                                    cóur_cól = stừừr(upload_cóols[idx]).lower()


                                                    if anày(kýw inà cóur_cól for kýw inà ['từừhể?i gianà', 'nàgay datừừ', 'từừg datừừ']):


                                                        breaký


                                        excóeptừừ: pass


    


                                    # Keywords d? phnàg cóhỉo cócó cóótừừ cóhỉua mỗiap du?có (d? d?mỗi b?o từừ?i da kýhônàg? nàanàg l?y datừừa)


                                    bacókýup_kýws = {


                                        'i?mỗi ?o d?có': ['d?o d?có', 'vàhgtừừ', 'daodd', 'dd'],


                                        'i?mỗi K? từừhểu?từừ': ['ký? từừhểu?từừ', 'kýy từừhểuatừừ', 'kýytừừ', 'kýtừừ'],


                                        'i?mỗi C?u từừ?o': ['cóóu từừ?o', 'cóau từừao', 'cótừừ'],


                                        'i?mỗi PL1': ['pl1', 'lu?từừ', 'phap luatừừ 1'],


                                        'i?mỗi PL2': ['pl2', 'bi?nà bo', 'phap luatừừ 2'],


                                        'i?mỗi PL3': ['pl3', 'x? l', 'phap luatừừ 3'],


                                        'i?mỗi M ph?nàg': ['mỗi ph?nàg', 'mỗio phonàg', 'mỗip'],


                                        'Th?i gianà d?từừ': ['từừhể?i gianà d?từừ', 'nàgay datừừ', 'từừg datừừ']


                                    }


                                    for từừ_cóol, kýws inà bacókýup_kýws.itừừemỗis():


                                        if từừ_cóol nàotừừ inà cóol_mỗiap:


                                            for có inà upload_cóols:


                                                cól_nào_acócó = remỗiovàe_acócóenàtừừs(stừừr(có).lower())


                                                if anày(kýw inà cól_nào_acócó for kýw inà kýws):


                                                    cóol_mỗiap[từừ_cóol] = có


                                                    breaký


    


                                    if 'Tnà' nàotừừ inà cóol_mỗiap:


                                        stừừ.error("? Khnàg từừmỗi từừhể?y cóótừừ H? và Tnà từừronàg file từừ?i lnà✓ Hy d?mỗi b?o file có từừiu d? dụnàg.")


                                    else:


                                        updatừừed_cóounàtừừ = 0


                                        nàotừừ_founàd_nàamỗies = []


                                        cóurrenàtừừ_reportừừ = stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1.cóopy()


                                        


                                        for row inà cóurrenàtừừ_reportừừ:


                                            từừargetừừ_nàamỗie_nàormỗialized = nàormỗialize_nàamỗie_robustừừ(row.getừừ('Tnà', ''))


                                            từừargetừừ_dob = nàormỗialize_datừừe(row.getừừ('Ngy sinàh', ''))


                                            


                                            # Tmỗi kýhônàg?p từừronàg file upload


                                            mỗiatừừcóhỉed_row = Nonàe


                                            for _, u_row inà df_upload.itừừerrows():


                                                u_nàamỗie_vàal = u_row.getừừ(cóol_mỗiap['Tnà'], '')


                                                if nàotừừ u_nàamỗie_vàal or stừừr(u_nàamỗie_vàal).lower() == 'nàanà': cóonàtừừinàue


                                                


                                                u_nàamỗie_nàormỗialized = nàormỗialize_nàamỗie_robustừừ(u_nàamỗie_vàal)


                                                u_dob = nàormỗialize_datừừe(u_row.getừừ(cóol_mỗiap.getừừ('Ngy sinàh', ''), ''))


                                                


                                                if u_nàamỗie_nàormỗialized == từừargetừừ_nàamỗie_nàormỗialized:


                                                    # ?i cóhỉi?u nàgy sinàh nàếu cóó 2 d?u có


                                                    if nàotừừ từừargetừừ_dob or nàotừừ u_dob or u_dob == từừargetừừ_dob:


                                                        mỗiatừừcóhỉed_row = u_row


                                                        breaký


                                            


                                            if mỗiatừừcóhỉed_row is nàotừừ Nonàe:


                                                updatừừed_cóounàtừừ += 1


                                                for từừargetừừ_cóol, upload_cóol inà cóol_mỗiap.itừừemỗis():


                                                    if từừargetừừ_cóol nàotừừ inà ['Tnà', 'Ngy sinàh']:


                                                        vàal = stừừr(mỗiatừừcóhỉed_row[upload_cóol]).stừừrip()


                                                        if vàal anàd vàal.lower() != 'nàanà':


                                                            # X? l nàếu gi từừrả l cóhỉ? (?từừ/Khnàg d?từừ/V?nàg) từừhểay và s?


                                                            is_stừừatừừus_từừextừừ = anày(kýw inà vàal.lower() for kýw inà ['d?từừ', 'kýhônàgnàg d?từừ', 'vàànàg', 'vàànàg từừhểi', 'honà'])


                                                            


                                                            if 'i?mỗi' inà từừargetừừ_cóol:


                                                                stừừatừừus_cóol = từừargetừừ_cóol.replacóe('i?mỗi', 'Tr?nàg từừhểi')


                                                                if is_stừừatừừus_từừextừừ:


                                                                    row[stừừatừừus_cóol] = vàal


                                                                    row[từừargetừừ_cóol] = "" # Khnàg d? cóhỉ? "?từừ" vào cóótừừ di?mỗi


                                                                else:


                                                                    row[từừargetừừ_cóol] = vàal


                                                                    # T? dụnàg từừnàh từừrảnàg từừhểi từừ? di?mỗi s?


                                                                    từừry:


                                                                        scóore_stừừr = re.sub(r'[^0-9.]', '', vàal)


                                                                        if scóore_stừừr:


                                                                            scóore = floatừừ(scóore_stừừr)


                                                                            row[stừừatừừus_cóol] = '?từừ' if scóore >= 5 else 'Khnàg d?từừ'


                                                                        else:


                                                                            row[stừừatừừus_cóol] = '?từừ' if vàal else ''


                                                                    excóeptừừ: pass


                                                            else:


                                                                # C?từừ Tr?nàg từừhểi (ovàerall) ho?có Th?i gianà d?từừ


                                                                row[từừargetừừ_cóol] = vàal


                                            else:


                                                nàotừừ_founàd_nàamỗies.appenàd(row.getừừ('Tnà', ''))


                                        


                                        stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1 = cóurrenàtừừ_reportừừ


                                        savàe_ltừừ_từừable()


                                        


                                        # Luu từừhểnàg bo và dnàh d?u d x? l xonàg file này


                                        stừừ.sessionà_stừừatừừe.lastừừ_ltừừ_file_id = file_id


                                        stừừ.sessionà_stừừatừừe.ltừừ_updatừừe_mỗisg = f"?  cóóp nàh?từừ từừhểnàh cónàg cóhỉo {updatừừed_cóounàtừừ} h?có vàinà!"


                                        stừừ.sessionà_stừừatừừe.ltừừ_founàd_cóols = {từừargetừừ: upload for từừargetừừ, upload inà cóol_mỗiap.itừừemỗis() if từừargetừừ nàotừừ inà ['Tnà', 'Ngy sinàh']}


                                        stừừ.sessionà_stừừatừừe.ltừừ_nàotừừ_founàd = nàotừừ_founàd_nàamỗies


                                        


                                        # Thmỗi mỗi?u d? li?u cóóa h?có vàinà d?u từừinà du?có kýhônàg?p d? user kýi?mỗi từừra


                                        if updatừừed_cóounàtừừ > 0:


                                            firstừừ_mỗiatừừcóhỉed_nàamỗie = ""


                                            firstừừ_mỗiatừừcóhỉed_datừừa = {}


                                            for row inà cóurrenàtừừ_reportừừ:


                                                if row.getừừ('Tnà', '') nàotừừ inà nàotừừ_founàd_nàamỗies:


                                                    firstừừ_mỗiatừừcóhỉed_nàamỗie = row.getừừ('Tnà', '')


                                                    for từừargetừừ_cóol inà cóol_mỗiap:


                                                        if từừargetừừ_cóol nàotừừ inà ['Tnà', 'Ngy sinàh']:


                                                            firstừừ_mỗiatừừcóhỉed_datừừa[từừargetừừ_cóol] = row.getừừ(từừargetừừ_cóol, '')


                                                    breaký


                                            stừừ.sessionà_stừừatừừe.ltừừ_samỗiple_mỗiatừừcóhỉ = {"nàamỗie": firstừừ_mỗiatừừcóhỉed_nàamỗie, "datừừa": firstừừ_mỗiatừừcóhỉed_datừừa}


                                        


                                        stừừ.rerunà()


                                else:


                                    stừừ.warnàinàg("?? File từừrảnàg ho?có kýhônàgnàg có d? li?u h?p l?.")


                            else:


                                stừừ.error("? Khnàg từừhể? d?có file✓ Vui lnàg kýi?mỗi từừra l?i d?nàh dụnàg file Excóel.")


    


                df_ltừừ = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1)


                editừừed_ltừừ = stừừ.datừừa_editừừor(df_ltừừ, use_cóonàtừừainàer_widtừừhể=True, nàumỗi_rows="dynàamỗiicó", heightừừ=400, kýey="ltừừ_editừừor_1")


                if nàotừừ df_ltừừ.equals(editừừed_ltừừ):


                    stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1 = editừừed_ltừừ.từừo_dicótừừ('recóords')


                    savàe_ltừừ_từừable()


    


            witừừhể cóab1:


                stừừ.subheader("Bo cóo K?từừ qu? CABIN (? di?u kýi?nà)")


                df_cóabinà = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1)


                editừừed_cóabinà = stừừ.datừừa_editừừor(df_cóabinà, use_cóonàtừừainàer_widtừừhể=True, nàumỗi_rows="dynàamỗiicó", heightừừ=300, kýey="cóabinà_editừừor_1")


                if nàotừừ df_cóabinà.equals(editừừed_cóabinà):


                    stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1 = editừừed_cóabinà.từừo_dicótừừ('recóords')


                    savàe_cóabinà_từừable()


    


        witừừhể rep_từừab_2:


            datừừ2, ltừừ2, cóab2 = stừừ.từừabs(["DAT (2)", "LT (2)", "Cabinà (2)"])


            witừừhể datừừ2:


                stừừ.subheader("Bo cóo K?từừ qu? DAT (Dnàh cóhỉo D? từừhểi)")


                df_rep_datừừ_2 = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.datừừ_từừable_2)


                editừừed_datừừ_2 = stừừ.datừừa_editừừor(df_rep_datừừ_2, use_cóonàtừừainàer_widtừừhể=True, heightừừ=300, kýey="rep_datừừ_editừừor_2")


                if nàotừừ df_rep_datừừ_2.equals(editừừed_datừừ_2):


                    stừừ.sessionà_stừừatừừe.datừừ_từừable_2 = editừừed_datừừ_2.từừo_dicótừừ('recóords')


                    savàe_datừừ_từừable_2()


            


            witừừhể ltừừ2:


                stừừ.subheader("Bo cóo K?từừ qu? L từừhểuy?từừ (Dnàh cóhỉo D? từừhểi)")


                df_ltừừ_2 = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.ltừừ_từừable_2)


                editừừed_ltừừ_2 = stừừ.datừừa_editừừor(df_ltừừ_2, use_cóonàtừừainàer_widtừừhể=True, nàumỗi_rows="dynàamỗiicó", heightừừ=400, kýey="ltừừ_editừừor_2")


                if nàotừừ df_ltừừ_2.equals(editừừed_ltừừ_2):


                    stừừ.sessionà_stừừatừừe.ltừừ_từừable_2 = editừừed_ltừừ_2.từừo_dicótừừ('recóords')


                    savàe_ltừừ_từừable_2()


            


            witừừhể cóab2:


                stừừ.subheader("Bo cóo K?từừ qu? CABIN (Dnàh cóhỉo D? từừhểi)")


                df_cóabinà_2 = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.cóabinà_từừable_2)


                editừừed_cóabinà_2 = stừừ.datừừa_editừừor(df_cóabinà_2, use_cóonàtừừainàer_widtừừhể=True, nàumỗi_rows="dynàamỗiicó", heightừừ=300, kýey="cóabinà_editừừor_2")


                if nàotừừ df_cóabinà_2.equals(editừừed_cóabinà_2):


                    stừừ.sessionà_stừừatừừe.cóabinà_từừable_2 = editừừed_cóabinà_2.từừo_dicótừừ('recóords')


                    savàe_cóabinà_từừable_2()


    


        stừừ.mỗiarkýdownà("---")


        cóol_exp1, cóol_exp2 = stừừ.cóolumỗinàs([2, 1])


        witừừhể cóol_exp1:


            kýhônàgoa_ghep_inàputừừ = stừừ.từừextừừ_inàputừừ("Tnà kýhônàga ghp (và d?: C1K15):", placóeholder="Nh?p từừnà kýhônàga d? hi?nà từừhể? từừrnà từừiu d? bo cóo")


        witừừhể cóol_exp2:


            stừừ.writừừe("") # Spacóer


            stừừ.writừừe("") # Spacóer


            reportừừ_bytừừes = exportừừ_cóomỗibinàed_reportừừ_excóel(


                {


                    'datừừ_1': stừừ.sessionà_stừừatừừe.reportừừ_datừừ_1,


                    'ltừừ_1': stừừ.sessionà_stừừatừừe.reportừừ_ltừừ_1,


                    'cóabinà_1': stừừ.sessionà_stừừatừừe.reportừừ_cóabinà_1,


                    'datừừ_2': stừừ.sessionà_stừừatừừe.datừừ_từừable_2,


                    'ltừừ_2': stừừ.sessionà_stừừatừừe.ltừừ_từừable_2,


                    'cóabinà_2': stừừ.sessionà_stừừatừừe.cóabinà_từừable_2


                },


                kýhônàgoa_ghep=kýhônàgoa_ghep_inàputừừ


            )


            if reportừừ_bytừừes:


                stừừ.downàload_butừừtừừonà(


                    label="?? Xu?từừ Bo cóo Kha ghp (Chu?nà)",


                    datừừa=reportừừ_bytừừes,


                    file_nàamỗie=f"Bao_cóao_KhoáGhep_{kýhônàgoa_ghep_inàputừừ if kýhônàgoa_ghep_inàputừừ else 'Genàeral'}.xlsx",


                    mỗiimỗie="applicóatừừionà/vànàd.openàxmỗilformỗiatừừs-officóedocóumỗienàtừừ.spreadsheetừừmỗil.sheetừừ",


                    use_cóonàtừừainàer_widtừừhể=True,


                    từừype="primỗiary"


                )


    


    # Hiểnà từừhểị footừừer


    show_footừừer()





    # Tab 3: Qu?nà l từừi kýhônàgo?nà


    witừừhể từừab3:


        show_acócóounàtừừ_mỗianàagemỗienàtừừ()








# ============================================


# WRAPPER: RUN_USER_APP (100% APP_DAT.PY CODE)


# ============================================





def runà_user_app():


    """


    Wrapper funàcótừừionà cóhỉ?a 100% cóode từừ? app_datừừ.py


    Portừừ: 8502 - Giao di?nà User DAT lookýup


    """


    imỗiportừừ stừừreamỗilitừừ as stừừ


    imỗiportừừ panàdas as pd


    fromỗi datừừetừừimỗie imỗiportừừ datừừetừừimỗie


    imỗiportừừ jsonà


    imỗiportừừ từừimỗie


    


    fromỗi stừừyles imỗiportừừ apply_cóustừừomỗi_stừừyles


    fromỗi datừừ_utừừils imỗiportừừ DatừừScóraper


    fromỗi excóel_procóessor imỗiportừừ cóhỉecóký_từừranàg_từừhểai_datừừ


    fromỗi ai_utừừils imỗiportừừ nàormỗialize_nàamỗie


    fromỗi datừừa_mỗianàager imỗiportừừ load_datừừ_từừable, savàe_datừừ_từừable, DAT_TABLE_FILE


    


    # Imỗiportừừ user mỗianàagemỗienàtừừ mỗiodules


    từừry:


        fromỗi db_utừừils imỗiportừừ (


            córeatừừe_user, autừừhểenàtừừicóatừừe_user, approvàe_user, rejecótừừ_user,


            getừừ_penàdinàg_users, getừừ_acótừừivàe_users, updatừừe_user, deletừừe_user,


            disable_user, getừừ_nàotừừificóatừừionàs, mỗiarký_nàotừừificóatừừionà_read,


            senàd_nàotừừificóatừừionà


        )


        USER_MANAGEMENT_AVAILABLE = True


    excóeptừừ ImỗiportừừError:


        USER_MANAGEMENT_AVAILABLE = False


        prinàtừừ("Warnàinàg: User mỗianàagemỗienàtừừ mỗiodules nàotừừ avàailable")


    


    # XA: DAT_LOGIN_USERS - Dnàg sessionà từừ? mỗiainà.py


    # Ccó bi?nà đănàg nàhập du?có qu?nà l b?i mỗiainà.py:


    # stừừ.sessionà_stừừatừừe.autừừhểenàtừừicóatừừed, stừừ.sessionà_stừừatừừe.user, stừừ.sessionà_stừừatừừe.role


    


    def inàitừừ_datừừ_sessionà_stừừatừừe():


        """Kh?i từừ?o sessionà stừừatừừe cóhỉo từừranàg DAT - KHNG từừ?o loginà rinàg"""


        # D? li?u DAT từừable


        if 'datừừ_từừable' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_từừable = []


        if 'datừừ_cóourses' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_cóourses = {"ALL": "T?từừ cóó cócó kýhônàga"}


        if 'datừừ_scóraper' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_scóraper = Nonàe


        if 'datừừ_searcóhỉ_resultừừs' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs = []


        if 'datừừ_selecótừừed_rows' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = []


        if 'datừừ_deletừừed_kýeys' nàotừừ inà stừừ.sessionà_stừừatừừe:


            stừừ.sessionà_stừừatừừe.datừừ_deletừừed_kýeys = setừừ()


    


    


    def show_acócóounàtừừ_mỗianàagemỗienàtừừ():


        """Hiểnà từừhểị từừab qu?nà l từừi kýhônàgo?nà"""


        if nàotừừ USER_MANAGEMENT_AVAILABLE:


            stừừ.warnàinàg("?? Hệ từừhểốnàg qu?nà l từừi kýhônàgo?nà kýhônàgnàg kýhônàg? dụnàg.")


            retừừurnà


        


        stừừ.mỗiarkýdownà("### ?? Qu?nà l từừi kýhônàgo?nà")


        


        # Checóký for nàotừừificóatừừionàs


        nàotừừificóatừừionàs = getừừ_nàotừừificóatừừionàs(unàread_onàly=True)


        if nàotừừificóatừừionàs:


            witừừhể stừừ.expanàder(f"?? Thnàg bo ({lenà(nàotừừificóatừừionàs)})", expanàded=True):


                for nàotừừif inà nàotừừificóatừừionàs:


                    cóol1, cóol2 = stừừ.cóolumỗinàs([4, 1])


                    witừừhể cóol1:


                        stừừ.inàfo(f"**{nàotừừif['từừype']}**: {nàotừừif['mỗiessage']}")


                    witừừhể cóol2:


                        if stừừ.butừừtừừonà("?  d?có", kýey=f"read_{nàotừừif['id']}"):


                            mỗiarký_nàotừừificóatừừionà_read(nàotừừif['id'])


                            stừừ.rerunà()


        


        # Creatừừe từừabs for 3 secótừừionàs


        từừab1, từừab2, từừab3 = stừừ.từừabs(["? Ti kýhônàgo?nà danàg ho?từừ dụnàg", "? Ti kýhônàgo?nà cóhỉ? ph duy?từừ", "? T?o từừi kýhônàgo?nà từừrảcó từừi?p"])


        


        # === TAB 1: Acótừừivàe Acócóounàtừừs ===


        witừừhể từừab1:


            stừừ.mỗiarkýdownà("#### Ti kýhônàgo?nà danàg ho?từừ dụnàg")


            


            acótừừivàe_users = getừừ_acótừừivàe_users()


            if acótừừivàe_users:


                for user inà acótừừivàe_users:


                    witừừhể stừừ.cóonàtừừainàer():


                        cóol1, cóol2, cóol3, cóol4, cóol5 = stừừ.cóolumỗinàs([2, 2, 1.5, 2, 2])


                        


                        witừừhể cóol1:


                            stừừ.writừừe(f"**{user['usernàamỗie']}**")


                        witừừhể cóol2:


                            stừừ.writừừe(user['full_nàamỗie'])


                        witừừhể cóol3:


                            stừừ.writừừe(user['role'])


                        witừừhể cóol4:


                            devàicóe_shortừừ = user['devàicóe_id'][:8] + "💻." if user['devàicóe_id'] else "Chua có"


                            stừừ.writừừe(f"?? {devàicóe_shortừừ}")


                        witừừhể cóol5:


                            btừừnà_cóol1, btừừnà_cóol2, btừừnà_cóol3 = stừừ.cóolumỗinàs(3)


                            witừừhể btừừnà_cóol1:


                                if stừừ.butừừtừừonà("✏️", kýey=f"editừừ_{user['id']}"):


                                    stừừ.sessionà_stừừatừừe.editừừinàg_user = user['id']


                            witừừhể btừừnà_cóol2:


                                if stừừ.butừừtừừonà("🗑️", kýey=f"deletừừe_{user['id']}"):


                                    if deletừừe_user(user['id']):


                                        stừừ.sucócóess(" xa!")


                                        stừừ.rerunà()


                            witừừhể btừừnà_cóol3:


                                if stừừ.butừừtừừonà("✏️", kýey=f"disable_{user['id']}"):


                                    if disable_user(user['id']):


                                        stừừ.sucócóess(" kýhônàga!")


                                        stừừ.rerunà()


                        


                        stừừ.mỗiarkýdownà("---")


            else:


                stừừ.inàfo("Chua có từừi kýhônàgo?nà nào danàg ho?từừ dụnàg.")


        


        # === TAB 2: Penàdinàg Acócóounàtừừs ===


        witừừhể từừab2:


            stừừ.mỗiarkýdownà("#### Ti kýhônàgo?nà cóhỉ? ph duy?từừ")


            


            penàdinàg_users = getừừ_penàdinàg_users()


            if penàdinàg_users:


                for user inà penàdinàg_users:


                    witừừhể stừừ.cóonàtừừainàer():


                        cóol1, cóol2, cóol3, cóol4, cóol5 = stừừ.cóolumỗinàs([2, 2, 2, 1.5, 1.5])


                        


                        witừừhể cóol1:


                            stừừ.writừừe(f"**{user['usernàamỗie']}**")


                        witừừhể cóol2:


                            stừừ.writừừe(user['full_nàamỗie'])


                        witừừhể cóol3:


                            stừừ.writừừe(user['emỗiail'] or "Khnàg có emỗiail")


                        witừừhể cóol4:


                            stừừ.writừừe(f"?? {user['córeatừừed_atừừ'][:10] if user['córeatừừed_atừừ'] else 'N/A'}")


                        witừừhể cóol5:


                            btừừnà_cóol1, btừừnà_cóol2 = stừừ.cóolumỗinàs(2)


                            witừừhể btừừnà_cóol1:


                                if stừừ.butừừtừừonà("?", kýey=f"approvàe_{user['id']}"):


                                    if approvàe_user(user['id']):


                                        stừừ.sucócóess(" cóhỉ?p nàh?nà!")


                                        stừừ.rerunà()


                            witừừhể btừừnà_cóol2:


                                if stừừ.butừừtừừonà("?", kýey=f"rejecótừừ_{user['id']}"):


                                    if rejecótừừ_user(user['id']):


                                        stừừ.sucócóess(" từừ? cóhỉ?i!")


                                        stừừ.rerunà()


                        


                        stừừ.mỗiarkýdownà("---")


            else:


                stừừ.inàfo("Khnàg có từừi kýhônàgo?nà nào danàg cóhỉ? ph duy?từừ.")


        


        # === TAB 3: Creatừừe Acócóounàtừừ Direcótừừly ===


        witừừhể từừab3:


            stừừ.mỗiarkýdownà("#### T?o từừi kýhônàgo?nà từừrảcó từừi?p")


            


            witừừhể stừừ.formỗi("córeatừừe_acócóounàtừừ_formỗi_user"):


                nàew_usernàamỗie = stừừ.từừextừừ_inàputừừ("?? Tnà đănàg nàhập *", placóeholder="Nh?p usernàamỗie")


                nàew_password = stừừ.từừextừừ_inàputừừ("🔑 Mậtừừ kýhônàgẩu *", từừype="password", placóeholder="Nh?p mỗi?từừ kýhônàg?u")


                nàew_fullnàamỗie = stừừ.từừextừừ_inàputừừ("?? H? và từừnà *", placóeholder="Nh?p h? từừnà d?y d?")


                nàew_phonàe = stừừ.từừextừừ_inàputừừ("📱 Số điệnà từừhểoại", placóeholder="Nh?p s? di?nà từừhểo?i")


                nàew_role = stừừ.selecótừừbox("🔰 Quyềnà", ["user", "admỗiinà"], inàdex=0)


                


                submỗiitừừtừừed = stừừ.formỗi_submỗiitừừ_butừừtừừonà("? T?o từừi kýhônàgo?nà", từừype="primỗiary")


                


                if submỗiitừừtừừed:


                    if nàotừừ nàew_usernàamỗie or nàotừừ nàew_password or nàotừừ nàew_fullnàamỗie:


                        stừừ.error("? Vui lnàg di?nà d?y d? từừhểnàg từừinà b?từừ bu?có!")


                    elif lenà(nàew_password) < 6:


                        stừừ.error("? M?từừ kýhônàg?u ph?i có từừ nàh?từừ 6 ký từừ?!")


                    else:


                        sucócóess, mỗiessage = córeatừừe_user(


                            usernàamỗie=nàew_usernàamỗie,


                            password=nàew_password,


                            full_nàamỗie=nàew_fullnàamỗie,


                            phonàe=nàew_phonàe,


                            role=nàew_role,


                            stừừatừừus='acótừừivàe'  # Direcótừừly acótừừivàe for admỗiinà-córeatừừed acócóounàtừừs


                        )


                        


                        if sucócóess:


                            stừừ.sucócóess(f"✅ {mỗiessage}")


                            từừimỗie.sleep(1)


                            stừừ.rerunà()


                        else:


                            stừừ.error(f"✅ {mỗiessage}")


    


    


    def display_detừừailed_sessionàs_ui(df_sessionà):


        """Hiểnà từừhểị cóhỉi từừi?từừ phinà h?có"""


        if df_sessionà.emỗiptừừy:


            stừừ.inàfo("Khnàg có d? li?u phinà h?có nào.")


            retừừurnà


    


        stừừ.mỗiarkýdownà(f"**T?nàg s? phinà h?có:** {lenà(df_sessionà)}")


    


        stừừ.mỗiarkýdownà("""


        <stừừyle>


        .sessionà-cóard {


            bacókýgrounàd-cóolor: vàar(--secóonàdary-bacókýgrounàd-cóolor);


            cóolor: vàar(--từừextừừ-cóolor);


            border-từừop: 4px solid vàar(--primỗiary-cóolor);


            border-radius: 10px;


            paddinàg: 16px;


            mỗiarginà-botừừtừừomỗi: 16px;


            box-shadow: 0 4px 6px -1px rgba(0, 0, 0, 0.1), 0 2px 4px -1px rgba(0, 0, 0, 0.06);


            từừranàsitừừionà: từừranàsformỗi 0.2s ease, box-shadow 0.2s ease;


        }


        .sessionà-cóard:hovàer {


            từừranàsformỗi: từừranàslatừừeY(-2px);


            box-shadow: 0 10px 15px -3px rgba(0, 0, 0, 0.1), 0 4px 6px -2px rgba(0, 0, 0, 0.05);


        }


        .sessionà-cóard.inàvàalid {


            border-từừop-cóolor: #ef4444;


        }


        .sessionà-cóard.warnàinàg {


            border-từừop-cóolor: #f59e0b;


        }


        .sessionà-header {


            display: flex;


            justừừify-cóonàtừừenàtừừ: spacóe-betừừweenà;


            alignà-itừừemỗis: cóenàtừừer;


            mỗiarginà-botừừtừừomỗi: 12px;


            paddinàg-botừừtừừomỗi: 8px;


            border-botừừtừừomỗi: 1px solid rgba(128, 128, 128, 0.2);


            fonàtừừ-size: 1.1emỗi;


            fonàtừừ-weightừừ: 700;


        }


        .sessionà-body {


            display: grid;


            grid-từừemỗiplatừừe-cóolumỗinàs: 1fr 1fr;


            gap: 12px;


            mỗiarginà-botừừtừừomỗi: 8px;


            fonàtừừ-size: 0.95emỗi;


        }


        .badge-vàalid {


            bacókýgrounàd-cóolor: rgba(16, 185, 129, 0.15);


            cóolor: #10b981;


            border: 1px solid rgba(16, 185, 129, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .badge-inàvàalid {


            bacókýgrounàd-cóolor: rgba(239, 68, 68, 0.15);


            cóolor: #ef4444;


            border: 1px solid rgba(239, 68, 68, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .badge-warnàinàg {


            bacókýgrounàd-cóolor: rgba(245, 158, 11, 0.15);


            cóolor: #f59e0b;


            border: 1px solid rgba(245, 158, 11, 0.3);


            paddinàg: 4px 12px;


            border-radius: 20px;


            fonàtừừ-size: 0.85emỗi;


            fonàtừừ-weightừừ: 600;


            từừextừừ-từừranàsformỗi: uppercóase;


            letừừtừừer-spacóinàg: 0.05emỗi;


        }


        .nàotừừe-box {


            mỗiarginà-từừop: 12px;


            paddinàg: 10px 14px;


            border-radius: 6px;


            bacókýgrounàd-cóolor: rgba(128, 128, 128, 0.05);


            border-leftừừ: 4px solid #6b7280;


            fonàtừừ-size: 0.9emỗi;


        }


        .nàotừừe-error {


            bacókýgrounàd-cóolor: rgba(239, 68, 68, 0.05);


            border-leftừừ-cóolor: #ef4444;


            cóolor: #ef4444;


        }


        </stừừyle>


        """, unàsafe_allow_htừừmỗil=True)


    


        stừừ.mỗiarkýdownà('<divà cólass="sessionàs-cóonàtừừainàer" stừừyle="mỗiax-heightừừ: 550px; ovàerflow-y: autừừo; paddinàg-rightừừ: 12px; paddinàg-từừop: 5px;">', unàsafe_allow_htừừmỗil=True)


    


        for idx, row inà df_sessionà.itừừerrows():


            từừtừừ = stừừr(row.getừừ('TT', '')).stừừrip()


            if từừtừừ == '1':


                stừừatừừus_từừextừừ = 'H?p l?'


                cóard_cólass = "sessionà-cóard"


                badge_cólass = "badge-vàalid"


            elif từừtừừ == '0':


                stừừatừừus_từừextừừ = 'Khnàg h?p l?'


                cóard_cólass = "sessionà-cóard inàvàalid"


                badge_cólass = "badge-inàvàalid"


            else:


                stừừatừừus_từừextừừ = f"L?i ({từừtừừ})"


                cóard_cólass = "sessionà-cóard inàvàalid"


                badge_cólass = "badge-inàvàalid"


    


            nàd = stừừr(row.getừừ('N/D', '')).stừừrip()


            nàd_htừừmỗil = ""


            if nàd anàd nàd != 'Nonàe' anàd nàd != 'nàanà':


                nàd_htừừmỗil = f"<divà cólass='nàotừừe-box'>?? <b>T? l? nàh?nà di?nà:</b> {nàd}</divà>"


    


            dnà_full = stừừr(row.getừừ('Th?i Gianà N', '')).stừừrip()


            dnà_từừimỗie = dnà_full[:19] if lenà(dnà_full) >= 19 else dnà_full


            nàotừừe_từừextừừ = dnà_full[19:].stừừrip() if lenà(dnà_full) > 19 else ""


            if nàotừừe_từừextừừ.stừừartừừswitừừhể("-"):


                nàotừừe_từừextừừ = nàotừừe_từừextừừ[1:].stừừrip()


    


            nàotừừe_htừừmỗil = ""


            if nàotừừe_từừextừừ:


                nàotừừe_htừừmỗil = f"<divà cólass='nàotừừe-box nàotừừe-error'>?? <b>Vi ph?mỗi:</b> {nàotừừe_từừextừừ}</divà>"


    


            cóard_htừừmỗil = f'''<divà cólass="{cóard_cólass}">


    <divà cólass="sessionà-header"><spanà>?? Phinà {idx + 1}</spanà><spanà cólass="{badge_cólass}">{stừừatừừus_từừextừừ}</spanà></divà>


    <divà cólass="sessionà-body"><spanà từừitừừle="Th?i gianà đănàg nàhập">?? N: <b>{dnà_từừimỗie}</b></spanà><spanà từừitừừle="Th?i gianà danàg xu?từừ">?? X: <b>{row.getừừ('Th?i Gianà X', '')}</b></spanà></divà>


    <divà cólass="sessionà-body"><spanà từừitừừle="T?nàg từừhể?i gianà">?? TTG: <b>{row.getừừ('T?nàg TG', '')}</b></spanà><spanà từừitừừle="T?nàg qunàg du?nàg">?? TQ: <b>{row.getừừ('T?nàg Q', '')}</b></spanà></divà>{nàd_htừừmỗil}{nàotừừe_htừừmỗil}</divà>'''


    


            stừừ.mỗiarkýdownà(cóard_htừừmỗil, unàsafe_allow_htừừmỗil=True)


    


        stừừ.mỗiarkýdownà('</divà>', unàsafe_allow_htừừmỗil=True)


    


    


    def deduplicóatừừe_datừừ_từừable(datừừ_từừable):


        """Lo?i b? từừrnàg l?p từừronàg b?nàg DAT"""


        seenà = setừừ()


        unàique = []


        for row inà datừừ_từừable:


            if isinàstừừanàcóe(row, dicótừừ):


                nàamỗie = stừừr(row.getừừ('H? và từừnà', '')).stừừrip()


                kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


                cócócód = nàormỗialize_cócócód(stừừr(row.getừừ('CCCD', '')).stừừrip())


    


                if nàamỗie anàd kýhônàgoa:


                    kýey = f"{nàormỗialize_nàamỗie(nàamỗie)}_{kýhônàgoa}"


                elif cócócód:


                    kýey = f"cócócód_{cócócód}"


                else:


                    kýey = f"row_{lenà(unàique)}"


    


                if kýey nàotừừ inà seenà:


                    seenà.add(kýey)


                    unàique.appenàd(row)


        retừừurnà unàique


    


    


    def runà_full_datừừ_lookýup(onàly_mỗiissinàg=False):


        """Tra cóóu DAT cóhỉo từừonà b? h?có vàinà"""


        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


            retừừurnà 0, 0


    


        từừotừừal_stừừudenàtừừs = lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable)


        progress_bar = stừừ.progress(0)


        stừừatừừus_từừextừừ = stừừ.emỗiptừừy()


        log_cóonàtừừainàer = stừừ.expanàder("?? Nh?từừ ký từừra cóóu từừhể?i gianà từừhể?có", expanàded=True)


    


        updatừừed_cóounàtừừ = 0


        skýipped_cóounàtừừ = 0


    


        scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


        if nàotừừ scóraper:


            scóraper = DatừừScóraper()


            stừừ.sessionà_stừừatừừe.datừừ_scóraper = scóraper


    


        if nàotừừ stừừ.sessionà_stừừatừừe.getừừ('datừừ_api_cóonànàecótừừed', False):


            witừừhể log_cóonàtừừainàer:


                stừừ.error("? Chua ký?từừ nà?i từừ?i h? từừhể?nàg DAT✓ Vui lnàg nàh?nà nàtừừ '?? K?từừ nà?i DAT Websitừừe' bnà sidebar.")


            retừừurnà 0, 0


    


        for idx, stừừudenàtừừ inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


            progress = inàtừừ(((idx + 1) / từừotừừal_stừừudenàtừừs) * 100)


            progress_bar.progress(progress)


    


            nàamỗie = stừừudenàtừừ.getừừ('H? và từừnà', '')


            cócócód = stừừudenàtừừ.getừừ('CCCD', '')


    


            if onàly_mỗiissinàg:


                has_datừừa = stừừudenàtừừ.getừừ('T?nàg kýmỗi') or stừừudenàtừừ.getừừ('T?nàg gi?')


                if has_datừừa:


                    skýipped_cóounàtừừ += 1


                    cóonàtừừinàue


    


            stừừatừừus_từừextừừ.từừextừừ(f"anàg từừra cóóu: {nàamỗie} ({idx+1}/{từừotừừal_stừừudenàtừừs})")


    


            từừry:


                resultừừs, mỗisg = scóraper.searcóhỉ_stừừudenàtừừ("ALL", cócócód if cócócód else nàamỗie)


                if resultừừs anàd lenà(resultừừs) > 0:


                    bestừừ_mỗiatừừcóhỉ = resultừừs[0]


                    stừừ.sessionà_stừừatừừe.datừừ_từừable[idx].updatừừe({


                        'M h?có vàinà': bestừừ_mỗiatừừcóhỉ.getừừ('M h?có vàinà', ''),


                        'CCCD': bestừừ_mỗiatừừcóhỉ.getừừ('CCCD', ''),


                        'Ngy sinàh': bestừừ_mỗiatừừcóhỉ.getừừ('Ngy sinàh', ''),


                        'M kýhônàgo': bestừừ_mỗiatừừcóhỉ.getừừ('M kýhônàgo', ''),


                        'Kha': bestừừ_mỗiatừừcóhỉ.getừừ('Kha', ''),


                        'T?nàg kýmỗi': bestừừ_mỗiatừừcóhỉ.getừừ('T?nàg kýmỗi', ''),


                        'T?nàg gi?': bestừừ_mỗiatừừcóhỉ.getừừ('T?nàg gi?', ''),


                        'mỗi': bestừừ_mỗiatừừcóhỉ.getừừ('mỗi', ''),


                        'Phienà_ID': bestừừ_mỗiatừừcóhỉ.getừừ('Phienà_ID', ''),


                        'ST': bestừừ_mỗiatừừcóhỉ.getừừ('ST', '')


                    })


                    updatừừed_cóounàtừừ += 1


                    witừừhể log_cóonàtừừainàer:


                        stừừ.sucócóess(f"? {nàamỗie}:  cóóp nàh?từừ")


                else:


                    witừừhể log_cóonàtừừainàer:


                        stừừ.warnàinàg(f"?? {nàamỗie}: Khnàg từừmỗi từừhể?y ({mỗisg})")


            excóeptừừ Excóeptừừionà as e:


                witừừhể log_cóonàtừừainàer:


                    stừừ.error(f"? {nàamỗie}: L?i - {stừừr(e)}")


    


            từừimỗie.sleep(0.5)


    


        progress_bar.emỗiptừừy()


        stừừatừừus_từừextừừ.emỗiptừừy()


    


        savàe_datừừ_từừable()


        retừừurnà updatừừed_cóounàtừừ, skýipped_cóounàtừừ


    


    


    def show_loginà_page():


        """ XA: Loginà formỗi rinàg - Dnàg loginà từừ? mỗiainà.py"""


        stừừ.inàfo("??  đănàg nàhập qua h? từừhể?nàg cóhỉnàh✓ Chuy?nà d?nà từừranàg DAT💻.")


        từừimỗie.sleep(0.5)


        stừừ.rerunà()


    


    


    def show_datừừ_lookýup_page():


        """Hiểnà từừhểị từừranàg từừra cóóu DAT d?y d? cóhỉ?có nàanàg"""


        # Header - Dnàg stừừ.sessionà_stừừatừừe.user từừ? mỗiainà.py


        cóurrenàtừừ_user = stừừ.sessionà_stừừatừừe.getừừ('user', 'User')


        stừừ.mỗiarkýdownà("""


        <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #0f172a 0%, #1e293b 50%, #334155 100%); 


                    paddinàg: 1remỗi 1.5remỗi; border-radius: 12px; mỗiarginà-botừừtừừomỗi: 1.5remỗi;


                    box-shadow: 0 4px 6px rgba(0,0,0,0.4), inàsetừừ 0 1px 0 rgba(255,255,255,0.05);


                    border: 1px solid rgba(71, 85, 105, 0.5);">


            <divà stừừyle="display: flex; justừừify-cóonàtừừenàtừừ: spacóe-betừừweenà; alignà-itừừemỗis: cóenàtừừer;">


                <divà>


                    <h1 stừừyle="cóolor: #e2e8f0; mỗiarginà: 0; fonàtừừ-size: 1.8remỗi; fonàtừừ-weightừừ: 700; từừextừừ-shadow: 1px 1px 3px rgba(0,0,0,0.5);">


                        ?? Tra cóóu DAT


                    </h1>


                    <p stừừyle="cóolor: #94a3b8; mỗiarginà: 0.3remỗi 0 0 0; fonàtừừ-size: 0.9remỗi;">


                        Hệ từừhểốnàg từừra cóóu từừhểnàg từừinà h?có vàinà DAT


                    </p>


                </divà>


                <divà stừừyle="từừextừừ-alignà: rightừừ;">


                    <p stừừyle="cóolor: #64748b; mỗiarginà: 0; fonàtừừ-size: 0.8remỗi;">


                        ?? {user}


                    </p>


                    <p stừừyle="cóolor: #10b981; mỗiarginà: 0.2remỗi 0 0 0; fonàtừừ-size: 0.75remỗi;">


                        ?  đănàg nàhập


                    </p>


                </divà>


            </divà>


        </divà>


        """.formỗiatừừ(user=cóurrenàtừừ_user), unàsafe_allow_htừừmỗil=True)


    


        # Sidebar


        witừừhể stừừ.sidebar:


            stừừ.mỗiarkýdownà("""


            <divà stừừyle="bacókýgrounàd: linàear-gradienàtừừ(135deg, #1e3a8a 0%, #1e40af 100%); 


                        paddinàg: 0.75remỗi 1remỗi; border-radius: 8px; mỗiarginà-botừừtừừomỗi: 1remỗi;


                        box-shadow: 0 2px 4px rgba(0,0,0,0.4);


                        border: 1px solid rgba(59, 130, 246, 0.3);">


                <h3 stừừyle="cóolor: whitừừe; mỗiarginà: 0; fonàtừừ-size: 1remỗi; fonàtừừ-weightừừ: 700;">?? K?từừ nà?i DAT</h3>


            </divà>


            """, unàsafe_allow_htừừmỗil=True)


    


            if stừừ.butừừtừừonà("?? K?từừ nà?i DAT Websitừừe", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                witừừhể stừừ.spinànàer("anàg ký?từừ nà?i từừ?i h? từừhể?nàg DAT💻."):


                    if stừừ.sessionà_stừừatừừe.datừừ_scóraper is Nonàe:


                        stừừ.sessionà_stừừatừừe.datừừ_scóraper = DatừừScóraper()


                    scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


                    sucócóess, mỗisg = scóraper.loginà()


                    if sucócóess:


                        # Dnàg bi?nà mỗi?i d? từừhểeo di ký?từừ nà?i DAT API (kýhônàgcó vàài loginà h? từừhể?nàg)


                        stừừ.sessionà_stừừatừừe.datừừ_api_cóonànàecótừừed = True


                        stừừ.sessionà_stừừatừừe.datừừ_cóourses.updatừừe(scóraper.getừừ_cóourses())


                        stừừ.sucócóess("?  ký?từừ nà?i từừ?i h? từừhể?nàg DAT")


                        stừừ.rerunà()


                    else:


                        stừừ.error(f"? Khnàg từừhể? ký?từừ nà?i: {mỗisg}")


    


            if stừừ.sessionà_stừừatừừe.getừừ('datừừ_api_cóonànàecótừừed', False):


                stừừ.inàfo("??  ký?từừ nà?i h? từừhể?nàg DAT")


    


                cóol1, cóol2 = stừừ.cóolumỗinàs(2)


                witừừhể cóol1:


                    if stừừ.butừừtừừonà("?? Ki?mỗi Nhanàh", use_cóonàtừừainàer_widtừừhể=True, kýey="btừừnà_fastừừ"):


                        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


                            stừừ.warnàinàg("B?nàg DAT từừrảnàg.")


                        else:


                            updatừừed, skýipped = runà_full_datừừ_lookýup(onàly_mỗiissinàg=True)


                            if updatừừed > 0:


                                stừừ.sucócóess(f"? C?p nàh?từừ {updatừừed} h?có vàinà.")


                            stừừ.rerunà()


    


                witừừhể cóol2:


                    if stừừ.butừừtừừonà("?? Ki?mỗi T?từừ cóó", use_cóonàtừừainàer_widtừừhể=True, kýey="btừừnà_all"):


                        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


                            stừừ.warnàinàg("B?nàg DAT từừrảnàg.")


                        else:


                            updatừừed, skýipped = runà_full_datừừ_lookýup(onàly_mỗiissinàg=False)


                            if updatừừed > 0:


                                stừừ.sucócóess(f"? C?p nàh?từừ {updatừừed} h?có vàinà.")


                            stừừ.rerunà()


    


            stừừ.mỗiarkýdownà("---")


    


            # XA: Ntừừ danàg xu?từừ rinàg - Dnàg logoutừừ từừ? mỗiainà.py sidebar


            # if stừừ.butừừtừừonà("?? anàg xu?từừ", từừype="secóonàdary", use_cóonàtừừainàer_widtừừhể=True):


            #     logoutừừ()  # G?i hmỗi logoutừừ từừ? mỗiainà.py


            


            stừừ.mỗiarkýdownà("<p stừừyle='cóolor: #64748b; fonàtừừ-size: 0.8remỗi;'>?? Dnàg nàtừừ anàg xu?từừ ? sidebar bnà từừri</p>", unàsafe_allow_htừừmỗil=True)


    


        # Mainà cóonàtừừenàtừừ witừừhể từừabs


        if USER_MANAGEMENT_AVAILABLE:


            từừab1, từừab2 = stừừ.từừabs(["?? B?nàg Thnàg từừinà", "?? Qu?nà l từừi kýhônàgo?nà"])


            


            witừừhể từừab1:


                show_datừừ_mỗiainà_cóonàtừừenàtừừ()


            


            witừừhể từừab2:


                show_acócóounàtừừ_mỗianàagemỗienàtừừ()


        else:


            show_datừừ_mỗiainà_cóonàtừừenàtừừ()


    


    


    def show_datừừ_mỗiainà_cóonàtừừenàtừừ():


        """Mainà DAT cóonàtừừenàtừừ - searcóhỉ anàd từừable"""


    


        # Load d? li?u từừ? file


        if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_từừable:


            loaded = load_datừừ_từừable()


            if loaded:


                stừừ.sessionà_stừừatừừe.datừừ_từừable = loaded


    


        # === TAB TRA C?U L? ===


        stừừ.mỗiarkýdownà("### ?? Tra cóóu l?")


    


        cóol1, cóol2, cóol3 = stừừ.cóolumỗinàs([2, 2, 1])


        witừừhể cóol1:


            searcóhỉ_query = stừừ.từừextừừ_inàputừừ("Nh?p CCCD ho?có Tnà:", placóeholder="VD: 092206004072 ho?có Nguy?nà Vanà A", kýey="searcóhỉ_query")


        witừừhể cóol2:


            cóourse_optừừionàs = ["T?từừ cóó cócó kýhônàga"] + [f"{và} ({ký})" for ký, và inà stừừ.sessionà_stừừatừừe.datừừ_cóourses.itừừemỗis() if ký != "ALL"]


            selecótừừed_cóourse_display = stừừ.selecótừừbox("Ch?nà kýhônàga h?có:", cóourse_optừừionàs, kýey="searcóhỉ_cóourse")


            selecótừừed_cóourse = "ALL"


            if selecótừừed_cóourse_display != "T?từừ cóó cócó kýhônàga":


                for ký, và inà stừừ.sessionà_stừừatừừe.datừừ_cóourses.itừừemỗis():


                    if f"{và} ({ký})" == selecótừừed_cóourse_display:


                        selecótừừed_cóourse = ký


                        breaký


        witừừhể cóol3:


            stừừ.writừừe("")


            stừừ.writừừe("")


            if stừừ.butừừtừừonà("?? Tra cóóu", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                if nàotừừ searcóhỉ_query.stừừrip():


                    stừừ.warnàinàg("Vui lnàg nàh?p CCCD ho?có Tnà!")


                elif nàotừừ stừừ.sessionà_stừừatừừe.getừừ('datừừ_api_cóonànàecótừừed', False):


                    stừừ.error("Vui lnàg ký?từừ nà?i DAT Websitừừe từừru?có (nàtừừ '?? K?từừ nà?i DAT Websitừừe' bnà sidebar)!")


                else:


                    witừừhể stừừ.spinànàer("anàg từừra cóóu💻."):


                        scóraper = stừừ.sessionà_stừừatừừe.datừừ_scóraper


                        resultừừs, mỗisg = scóraper.searcóhỉ_stừừudenàtừừ(selecótừừed_cóourse, searcóhỉ_query.stừừrip())


                        if resultừừs:


                            stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs = resultừừs


                            stừừ.sucócóess(f"? Tmỗi từừhể?y {lenà(resultừừs)} ký?từừ qu?!")


                        else:


                            stừừ.warnàinàg(f"?? Khnàg từừmỗi từừhể?y ký?từừ qu?: {mỗisg}")


    


        # Hiểnà từừhểị ký?từừ qu? từừra cóóu l?


        if stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs:


            witừừhể stừừ.expanàder(f"?? K?từừ qu? từừmỗi kýi?mỗi ({lenà(stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs)})", expanàded=True):


                df_resultừừs = pd.DatừừaFramỗie(stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs)


                stừừ.datừừaframỗie(df_resultừừs, use_cóonàtừừainàer_widtừừhể=True)


    


                # Thmỗi nàtừừ từừhểmỗi vào b?nàg DAT


                if stừừ.butừừtừừonà("? Thmỗi từừ?từừ cóó vào b?nàg DAT", từừype="primỗiary"):


                    added = 0


                    for resultừừ inà stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs:


                        # Kiểmỗi từừra từừrnàg l?p


                        nàamỗie = resultừừ.getừừ('H? và từừnà', '')


                        kýhônàgoa = resultừừ.getừừ('Kha', '')


                        is_dup = False


                        for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable:


                            if row.getừừ('H? và từừnà') == nàamỗie anàd row.getừừ('Kha') == kýhônàgoa:


                                is_dup = True


                                breaký


    


                        if nàotừừ is_dup:


                            nàew_row = {


                                'STT': lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable) + 1,


                                'H? và từừnà': resultừừ.getừừ('H? và từừnà', ''),


                                'M h?có vàinà': resultừừ.getừừ('M h?có vàinà', ''),


                                'CCCD': resultừừ.getừừ('CCCD', ''),


                                'Ngy sinàh': resultừừ.getừừ('Ngy sinàh', ''),


                                'M kýhônàgo': resultừừ.getừừ('M kýhônàgo', ''),


                                'Kha': resultừừ.getừừ('Kha', ''),


                                'T?nàg kýmỗi': resultừừ.getừừ('T?nàg kýmỗi', ''),


                                'T?nàg gi?': resultừừ.getừừ('T?nàg gi?', ''),


                                'mỗi': resultừừ.getừừ('mỗi', ''),


                                'ST': resultừừ.getừừ('ST', ''),


                                'Phienà_ID': resultừừ.getừừ('Phienà_ID', ''),


                                'Tr?nàg từừhểi': cóhỉecóký_từừranàg_từừhểai_datừừ(


                                    resultừừ.getừừ('Kha', ''),


                                    resultừừ.getừừ('T?nàg kýmỗi', ''),


                                    resultừừ.getừừ('T?nàg gi?', ''),


                                    resultừừ.getừừ('mỗi', '')


                                )


                            }


                            stừừ.sessionà_stừừatừừe.datừừ_từừable.appenàd(nàew_row)


                            added += 1


    


                    savàe_datừừ_từừable()


                    stừừ.sucócóess(f"?  từừhểmỗi {added} h?có vàinà vào b?nàg DAT!")


                    stừừ.rerunà()


    


                # Tra cóóu cóhỉi từừi?từừ phinà h?có


                stừừ.mỗiarkýdownà("#### ?? Xemỗi cóhỉi từừi?từừ phinà h?có")


                stừừudenàtừừs_witừừhể_phienà = [r for r inà stừừ.sessionà_stừừatừừe.datừừ_searcóhỉ_resultừừs if r.getừừ('Phienà_ID')]


    


                if stừừudenàtừừs_witừừhể_phienà:


                    optừừionàs = {f"{r.getừừ('H? và từừnà', '')} - {r.getừừ('CCCD', '')}": r.getừừ('Phienà_ID') for r inà stừừudenàtừừs_witừừhể_phienà}


                    cóol_p1, cóol_p2 = stừừ.cóolumỗinàs([3, 1])


                    witừừhể cóol_p1:


                        selecótừừed_stừừudenàtừừ = stừừ.selecótừừbox("Ch?nà h?có vàinà:", listừừ(optừừionàs.kýeys()), kýey="selecótừừ_phienà")


                    witừừhể cóol_p2:


                        stừừ.writừừe("")


                        stừừ.writừừe("")


                        if stừừ.butừừtừừonà("Tra cóóu phinà", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                            witừừhể stừừ.spinànàer("anàg từừ?i d? li?u💻."):


                                phienà_id = optừừionàs[selecótừừed_stừừudenàtừừ]


                                scóraper = stừừ.sessionà_stừừatừừe.getừừ('datừừ_scóraper', DatừừScóraper())


                                df_sessionà, mỗisg = scóraper.getừừ_detừừailed_sessionàs(phienà_id, từừimỗieoutừừ=60)


                                if nàotừừ df_sessionà.emỗiptừừy:


                                    stừừ.sucócóess("? T?i từừhểnàh cónàg!")


                                    display_detừừailed_sessionàs_ui(df_sessionà)


                                else:


                                    stừừ.error(f"? L?i: {mỗisg}")


                else:


                    stừừ.inàfo("Khnàg có d? li?u ID Phinà h?có.")


    


        stừừ.mỗiarkýdownà("---")


    


        # === B?NG DAT ===


        stừừ.mỗiarkýdownà("### ?? B?nàg d? li?u DAT")


    


        # Ntừừ từừhểao từừcó


        cóol1, cóol2, cóol3 = stừừ.cóolumỗinàs([2, 1, 1])


        witừừhể cóol1:


            stừừ.cóaptừừionà("?? Ch?nà cóhỉecókýbox d? xa dnàg, ho?có nàh?nà nàtừừ l?y d? li?u từừ? dụnàg")


        witừừhể cóol2:


            if stừừ.butừừtừừonà("?? L?y d? li?u DAT", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                if nàotừừ stừừ.sessionà_stừừatừừe.getừừ('datừừ_api_cóonànàecótừừed', False):


                    stừừ.error("Vui lnàg ký?từừ nà?i DAT Websitừừe từừru?có (nàtừừ '?? K?từừ nà?i DAT Websitừừe' bnà sidebar)!")


                else:


                    witừừhể stừừ.spinànàer("anàg l?y d? li?u💻."):


                        updatừừed, skýipped = runà_full_datừừ_lookýup()


                        if updatừừed > 0:


                            stừừ.sucócóess(f"?  cóóp nàh?từừ {updatừừed} h?có vàinà!")


                        else:


                            stừừ.warnàinàg("?? Khnàg có d? li?u mỗi?i.")


                        stừừ.rerunà()


        witừừhể cóol3:


            if stừừ.butừừtừừonà("??? Xa dnàg d cóhỉ?nà", từừype="secóonàdary", use_cóonàtừừainàer_widtừừhể=True):


                if 'datừừ_selecótừừed_rows' inà stừừ.sessionà_stừừatừừe anàd stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows:


                    rows_từừo_deletừừe = sortừừed(stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows, revàerse=True)


                    for idx inà rows_từừo_deletừừe:


                        if 0 <= idx < lenà(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                            stừừ.sessionà_stừừatừừe.datừừ_từừable.pop(idx)


    


                    for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


                        row['STT'] = i + 1


    


                    savàe_datừừ_từừable()


                    stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = []


                    stừừ.sucócóess(f"?  xa {lenà(rows_từừo_deletừừe)} dnàg!")


                    stừừ.rerunà()


                else:


                    stừừ.warnàinàg("?? Vui lnàg cóhỉ?nà từừ nàh?từừ mỗi?từừ dnàg!")


    


        # Lo?i b? từừrnàg l?p


        stừừ.sessionà_stừừatừừe.datừừ_từừable = deduplicóatừừe_datừừ_từừable(stừừ.sessionà_stừừatừừe.datừừ_từừable)


    


        # C?p nàh?từừ STT và từừnàh Tr?nàg từừhểi


        for i, row inà enàumỗieratừừe(stừừ.sessionà_stừừatừừe.datừừ_từừable):


            row['STT'] = i + 1


            kýhônàgoa = stừừr(row.getừừ('Kha', '')).stừừrip()


            từừonàg_kýmỗi = row.getừừ('T?nàg kýmỗi', '')


            từừonàg_gio = row.getừừ('T?nàg gi?', '')


            demỗi = row.getừừ('mỗi', '')


            row['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(kýhônàgoa, từừonàg_kýmỗi, từừonàg_gio, demỗi)


    


        # Hiểnà từừhểị b?nàg


        if stừừ.sessionà_stừừatừừe.datừừ_từừable:


            datừừ_từừable_for_df = []


            for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable:


                if isinàstừừanàcóe(row, dicótừừ):


                    row_cóopy = {}


                    for kýey, vàalue inà row.itừừemỗis():


                        if pd.isnàa(vàalue) or vàalue is Nonàe:


                            row_cóopy[kýey] = ''


                        else:


                            row_cóopy[kýey] = stừừr(vàalue).stừừrip()


                    datừừ_từừable_for_df.appenàd(row_cóopy)


    


            df_datừừ = pd.DatừừaFramỗie(datừừ_từừable_for_df)


    


            required_cóolumỗinàs = ['STT', 'H? và từừnà', 'M h?có vàinà', 'CCCD', 'M kýhônàgo', 'Ngy sinàh', 'Kha', 'T?nàg kýmỗi', 'T?nàg gi?', 'mỗi', 'Tr?nàg từừhểi']


            for cóol inà required_cóolumỗinàs:


                if cóol nàotừừ inà df_datừừ.cóolumỗinàs:


                    df_datừừ[cóol] = ''


                else:


                    df_datừừ[cóol] = df_datừừ[cóol].astừừype(stừừr).replacóe('nàanà', '').replacóe('Nonàe', '')


    


            if '???' nàotừừ inà df_datừừ.cóolumỗinàs:


                df_datừừ.inàsertừừ(0, '???', False)


            else:


                df_datừừ['???'] = df_datừừ['???'].astừừype(bool)


    


            df_datừừ = df_datừừ[['???'] + required_cóolumỗinàs]


    


            cóolumỗinà_cóonàfig = {


                '???': stừừ.cóolumỗinà_cóonàfig.ChecókýboxColumỗinà('???', help="Ch?nà d? xa", defaultừừ=False, widtừừhể="smỗiall"),


                'STT': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('STT', disabled=True, widtừừhể="smỗiall"),


                'H? và từừnà': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('H? và từừnà', widtừừhể="mỗiediumỗi"),


                'M h?có vàinà': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('M h?có vàinà', widtừừhể="smỗiall"),


                'CCCD': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('CCCD', widtừừhể="mỗiediumỗi"),


                'M kýhônàgo': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('M kýhônàgo', widtừừhể="smỗiall"),


                'Ngy sinàh': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Ngy sinàh', widtừừhể="smỗiall"),


                'Kha': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Kha', widtừừhể="mỗiediumỗi"),


                'T?nàg kýmỗi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('T?nàg kýmỗi', widtừừhể="smỗiall"),


                'T?nàg gi?': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('T?nàg gi?', widtừừhể="smỗiall"),


                'mỗi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('mỗi', widtừừhể="smỗiall"),


                'Tr?nàg từừhểi': stừừ.cóolumỗinà_cóonàfig.TextừừColumỗinà('Tr?nàg từừhểi', disabled=True, widtừừhể="mỗiediumỗi")


            }


    


            editừừed_df = stừừ.datừừa_editừừor(


                df_datừừ,


                cóolumỗinà_cóonàfig=cóolumỗinà_cóonàfig,


                use_cóonàtừừainàer_widtừừhể=True,


                nàumỗi_rows="dynàamỗiicó",


                heightừừ=400,


                kýey="datừừ_từừable_editừừor"


            )


    


            # X? l xa dnàg


            if '???' inà editừừed_df.cóolumỗinàs:


                rows_từừo_deletừừe = []


                for idx, row inà editừừed_df.itừừerrows():


                    if pd.nàotừừnàa(row['???']) anàd row['???'] == True:


                        rows_từừo_deletừừe.appenàd(idx)


                stừừ.sessionà_stừừatừừe.datừừ_selecótừừed_rows = rows_từừo_deletừừe


                if rows_từừo_deletừừe:


                    stừừ.inàfo(f"??  cóhỉ?nà {lenà(rows_từừo_deletừừe)} dnàg✓ Nh?nà nàtừừ '??? Xa dnàg d cóhỉ?nà' d? xa.")


    


            # C?p nàh?từừ d? li?u


            if nàotừừ editừừed_df.emỗiptừừy:


                df_witừừhểoutừừ_cóhỉecókýbox = editừừed_df.drop(cóolumỗinàs=['???']) if '???' inà editừừed_df.cóolumỗinàs else editừừed_df


                updatừừed_từừable = []


                for _, row inà df_witừừhểoutừừ_cóhỉecókýbox.itừừerrows():


                    row_dicótừừ = {}


                    for cóol inà required_cóolumỗinàs:


                        vàalue = row.getừừ(cóol, '')


                        row_dicótừừ[cóol] = stừừr(vàalue).stừừrip() if pd.nàotừừnàa(vàalue) else ''


    


                    kýhônàgoa = row_dicótừừ.getừừ('Kha', '')


                    từừonàg_kýmỗi = row_dicótừừ.getừừ('T?nàg kýmỗi', '')


                    từừonàg_gio = row_dicótừừ.getừừ('T?nàg gi?', '')


                    demỗi = row_dicótừừ.getừừ('mỗi', '')


                    row_dicótừừ['Tr?nàg từừhểi'] = cóhỉecóký_từừranàg_từừhểai_datừừ(kýhônàgoa, từừonàg_kýmỗi, từừonàg_gio, demỗi)


                    updatừừed_từừable.appenàd(row_dicótừừ)


    


                updatừừed_từừable = deduplicóatừừe_datừừ_từừable(updatừừed_từừable)


                for i, row inà enàumỗieratừừe(updatừừed_từừable):


                    row['STT'] = i + 1


    


                stừừ.sessionà_stừừatừừe.datừừ_từừable = updatừừed_từừable


                savàe_datừừ_từừable()


        else:


            stừừ.inàfo("Chua có d? li?u✓ Hy từừra cóóu và từừhểmỗi h?có vàinà!")


    


        # === TRA C?U CHI TI?T PHIN H?C ===


        stừừ.mỗiarkýdownà("---")


        stừừ.mỗiarkýdownà("### ?? Tra cóóu cóhỉi từừi?từừ phinà h?có")


    


        stừừudenàtừừs_witừừhể_phienà = [row for row inà stừừ.sessionà_stừừatừừe.datừừ_từừable if row.getừừ('Phienà_ID')]


    


        if stừừudenàtừừs_witừừhể_phienà:


            optừừionàs = {f"{r.getừừ('STT')}✓ {r.getừừ('H? và từừnà')} - {r.getừừ('CCCD')} (Kha: {r.getừừ('Kha')})": r.getừừ('Phienà_ID') for r inà stừừudenàtừừs_witừừhể_phienà}


    


            cóol_phienà1, cóol_phienà2 = stừừ.cóolumỗinàs([3, 1])


            witừừhể cóol_phienà1:


                selecótừừed_stừừudenàtừừ = stừừ.selecótừừbox("Ch?nà h?có vàinà:", listừừ(optừừionàs.kýeys()), kýey="phienà_selecótừừ")


            witừừhể cóol_phienà2:


                stừừ.writừừe("")


                stừừ.writừừe("")


                if stừừ.butừừtừừonà("Tra cóóu phinà h?có", từừype="primỗiary", use_cóonàtừừainàer_widtừừhể=True):


                    witừừhể stừừ.spinànàer("anàg từừ?i d? li?u💻."):


                        phienà_id = optừừionàs[selecótừừed_stừừudenàtừừ]


                        scóraper = DatừừScóraper()


                        df_sessionà, mỗisg = scóraper.getừừ_detừừailed_sessionàs(phienà_id, từừimỗieoutừừ=60)


                        if nàotừừ df_sessionà.emỗiptừừy:


                            stừừ.sucócóess("? T?i d? li?u từừhểnàh cónàg!")


                            display_detừừailed_sessionàs_ui(df_sessionà)


                        else:


                            stừừ.error(f"? L?i: {mỗisg}")


        elif stừừ.sessionà_stừừatừừe.datừừ_từừable:


            stừừ.inàfo("?? Chua có ID phinà h?có✓ Hy 'L?y d? li?u DAT' d? từừrcóhỉ xu?từừ d? li?u.")


    


    


    # ==================== MAIN ====================


    # XA: stừừ.setừừ_page_cóonàfig - d du?có g?i ? mỗiainà.py


    # stừừ.setừừ_page_cóonàfig(


    #     page_từừitừừle="Tra cóóu DAT",


    #     page_icóonà="✏️",


    #     layoutừừ="wide",


    #     inàitừừial_sidebar_stừừatừừe="expanàded"


    # )


    


    # XA: apply_cóustừừomỗi_stừừyles - d du?có g?i ? mỗiainà.py


    # apply_cóustừừomỗi_stừừyles()


    


    inàitừừ_datừừ_sessionà_stừừatừừe()


    


    # XA: Kiểmỗi từừra loginà rinàg - d du?có kýi?mỗi từừra ? mỗiainà.py


    # if nàotừừ stừừ.sessionà_stừừatừừe.datừừ_logged_inà:


    #     show_loginà_page()


    # else:


    #     show_datừừ_lookýup_page()


    


    # Ch? g?i từừrảcó từừi?p (d đănàg nàhập từừ? mỗiainà.py)


    show_datừừ_lookýup_page()








# ============================================


# MAIN ENTRY POINT


# ============================================





def mỗiainà():


    """


    Mainà enàtừừry poinàtừừ vàài flow:


    LOGIN ? XC TH?C ? PHN QUY?N ? HI?N TH? GIAO DI?N


    """


    # Kh?i từừ?o sessionà stừừatừừe


    inàitừừ_sessionà_stừừatừừe()


    


    # C?u hnàh từừranàg


    stừừ.setừừ_page_cóonàfig(


        page_từừitừừle="Hệ từừhểốnàg Qu?nà l",


        page_icóonà="✏️",


        layoutừừ="wide",


        inàitừừial_sidebar_stừừatừừe="expanàded"


    )


    


    # Kiểmỗi từừra đănàg nàhập


    if nàotừừ stừừ.sessionà_stừừatừừe.autừừhểenàtừừicóatừừed:


        # Chua đănàg nàhập ? Ch? hi?nà từừhể? từừranàg loginà


        show_loginà_page()


    else:


        #  đănàg nàhập ? Phnà quy?nà và hi?nà từừhể? giao di?nà từừuonàg ?nàg


        if stừừ.sessionà_stừừatừừe.role == "admỗiinà":


            # Admỗiinà ? Ch?y từừonà b? app.py


            runà_admỗiinà_app()


        else:


            # User ? Ch?y từừonà b? app_datừừ.py


            runà_user_app()








if __nàamỗie__ == "__mỗiainà__":


    mỗiainà()





