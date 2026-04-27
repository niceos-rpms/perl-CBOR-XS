Name:           perl-CBOR-XS
Version:        1.87
Release:        1%{?dist}
Summary:        CBOR serialization for Perl (XS)
Summary(ru):    CBOR-сериализация для Perl (XS)
License:        GPL-1.0-or-later AND (BSD-2-Clause OR GPL-2.0-or-later)
URL:            https://metacpan.org/release/CBOR-XS
Source0:        https://cpan.metacpan.org/authors/id/M/ML/MLEHMANN/CBOR-XS-%{version}.tar.gz

# RU: Используем системный libecb (удаляем/не используем bundled ecb.h).
# EN: Use system libecb (drop/do not use bundled ecb.h).
Patch0:         https://src.fedoraproject.org/rpms/perl-CBOR-XS/raw/rawhide/f/CBOR-XS-1.6-Include-ecb.h-from-system.patch
# RU: Подавляем/исправляем предупреждения компилятора.
# EN: Suppress/fix compiler warnings.
Patch1:         https://src.fedoraproject.org/rpms/perl-CBOR-XS/raw/rawhide/f/CBOR-XS-1.84-Cast-char-and-U8-where-needed.patch

Packager:       NICE SOFT GROUP LLC (ООО "НАЙС СОФТ ГРУПП") 5024245440 <niceos@ncsgp.ru>
Vendor:         NiceSOFT
Distribution:   NiceOS.Core
BugURL:         https://bugs.niceos.ru/
VCS:            https://specs.niceos.ru/rmps/%{name}

BuildArch:      %{_arch}

# RU: Инструменты Perl для сборки XS-модуля.
# EN: Perl toolchain for building an XS module.
BuildRequires:  perl
BuildRequires:  perl-devel
BuildRequires:  perl(ExtUtils::MakeMaker) >= 6.76

# RU: Нативные зависимости (системный libecb).
# EN: Native dependencies (system libecb).
BuildRequires:  libecb-static

# RU: Зависимости модуля (используются при сборке/выполнении).
# EN: Module dependencies (used for build/runtime).
BuildRequires:  perl(Canary::Stability)
BuildRequires:  perl(common::sense)
BuildRequires:  perl(Exporter)
BuildRequires:  perl(Math::BigFloat)
BuildRequires:  perl(Math::BigInt)
BuildRequires:  perl(Math::BigRat)
BuildRequires:  perl(Time::Piece)
BuildRequires:  perl(Types::Serialiser)
BuildRequires:  perl(URI)
BuildRequires:  perl(XSLoader)

# RU: Тестовый набор.
# EN: Test suite.
BuildRequires:  perl(Data::Dumper)
BuildRequires:  perl(Math::BigInt::FastCalc)
BuildRequires:  perl(Scalar::Util)
BuildRequires:  perl(Test::Harness)

# RU: Зависимости времени выполнения.
# EN: Runtime dependencies.
Requires:       perl(Math::BigFloat)
Requires:       perl(Math::BigInt)
Requires:       perl(Math::BigRat)
Requires:       perl(Time::Piece)
Requires:       perl(URI)

%description
CBOR::XS converts Perl data structures to and from CBOR (Concise Binary Object
Representation). CBOR is a fast binary serialization format that largely follows
the JSON data model.

%description -l ru
CBOR::XS — XS-модуль для преобразования структур данных Perl в формат CBOR
(Concise Binary Object Representation) и обратно. CBOR — быстрый двоичный формат
сериализации, близкий к модели данных JSON (почти надмножество): всё, что обычно
удобно представлять в JSON, как правило можно эффективно представить и в CBOR.

%package        tests
Summary:        Tests for %{name}
Summary(ru):    Тесты для %{name}
License:        GPL-1.0-or-later
BuildArch:      noarch
Requires:       %{name} = %{?epoch:%{epoch}:}%{version}-%{release}
Requires:       perl(Math::BigInt::FastCalc)
Requires:       perl(Test::Harness)

%description -n %{name}-tests
Tests shipped with %{name}. Execute them with:
"%{_libexecdir}/%{name}/test".

%description -l ru -n %{name}-tests
Набор тестов из %{name}. Запуск:
"%{_libexecdir}/%{name}/test".

%prep
%autosetup -n CBOR-XS-%{version} -p1

# RU: Удаляем встроенный ecb.h и используем системный libecb.
# EN: Remove bundled ecb.h and use system libecb.
rm -f ecb.h
# RU: Обновляем MANIFEST, чтобы в нём не осталось ссылок на удалённый файл.
# EN: Update MANIFEST so it does not reference the removed file.
%{__perl} -i -ne 'print $_ unless m{^ecb\.h}' MANIFEST

# RU: Копируем лицензию libecb, т.к. условия лицензирования этого требуют (путь зависит от установки libecb в системе).
# EN: Copy libecb license as required by its licensing terms (path depends on system libecb installation).
# install -m 0644 /usr/share/licenses/libecb-devel-0.20230911/LICENSE libecb.LICENSE

%build
PERL_MM_USE_DEFAULT=1 \
%{__perl} Makefile.PL \
    INSTALLDIRS=vendor \
    NO_PACKLIST=1 \
    NO_PERLLOCAL=1 \
    OPTIMIZE="%{optflags}" \
    </dev/null

%make_build

%install
%make_install

%perl_process_packlist
%perl_gen_filelist

%{_fixperms} %{buildroot}

# RU: Устанавливаем тесты в libexec для опционального запуска после установки.
# EN: Install tests into libexec for optional execution post-install.
install -d %{buildroot}%{_libexecdir}/%{name}
cp -a t %{buildroot}%{_libexecdir}/%{name}/t

cat > %{buildroot}%{_libexecdir}/%{name}/test <<'EOF'
#!/bin/sh
cd %{_libexecdir}/%{name} || exit 1
exec prove -I . -j "$(getconf _NPROCESSORS_ONLN 2>/dev/null || echo 1)" t
EOF
chmod 0755 %{buildroot}%{_libexecdir}/%{name}/test

%check
%make_build test

%post -p /sbin/ldconfig
%postun -p /sbin/ldconfig

%files -f %{name}.files
%license COPYING    
%doc Changes README

%files -n %{name}-tests
%{_libexecdir}/%{name}

%changelog
* Fri Jan 16 2026 NiceOS Team <niceos@ncsgp.ru> - 1.87-1
- Initial build for NiceOS (Первая сборка для НАЙС.ОС)
